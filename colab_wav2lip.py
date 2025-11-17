# Этот код запускается в Google Colab
# Создай новый notebook в Colab и вставь этот код по ячейкам

# ============= ЯЧЕЙКА 1: Установка зависимостей =============
!git clone https://github.com/Rudrabha/Wav2Lip.git
%cd Wav2Lip

!pip install -q youtube-dl
!pip install -q -r requirements.txt
!pip install flask pyngrok

# Скачиваем предобученную модель
!wget 'https://iiitaphyd-my.sharepoint.com/personal/radrabha_m_research_iiit_ac_in/_layouts/15/download.aspx?share=EdjI7bZlgApMqsVoEUUXpLsBxqXbn5z8VTmoxp55YNDcIA' -O 'checkpoints/wav2lip_gan.pth'


# ============= ЯЧЕЙКА 2: Импорты и настройка =============
import os
import cv2
import numpy as np
import torch
from flask import Flask, request, send_file
from pyngrok import ngrok
import tempfile
import subprocess

# Импорты из Wav2Lip
import sys
sys.path.append('Wav2Lip')

from models import Wav2Lip
import audio
import face_detection


# ============= ЯЧЕЙКА 3: Загрузка модели =============
device = 'cuda' if torch.cuda.is_available() else 'cpu'
print(f'Using device: {device}')

model_path = 'checkpoints/wav2lip_gan.pth'

def load_model():
    model = Wav2Lip()
    print("Loading checkpoint from:", model_path)
    checkpoint = torch.load(model_path, map_location=device)
    s = checkpoint["state_dict"]
    new_s = {}
    for k, v in s.items():
        new_s[k.replace('module.', '')] = v
    model.load_state_dict(new_s)
    model = model.to(device)
    model.eval()
    return model

wav2lip_model = load_model()
print("Model loaded successfully!")


# ============= ЯЧЕЙКА 4: Функции обработки =============
def get_smoothened_boxes(boxes, T=5):
    for i in range(len(boxes)):
        if i + T > len(boxes):
            window = boxes[len(boxes) - T:]
        else:
            window = boxes[i : i + T]
        boxes[i] = np.mean(window, axis=0)
    return boxes

def face_detect(images):
    detector = face_detection.detection.sfd.SFDDetector(device=device, verbose=False)
    batch_size = 16
    
    predictions = []
    for i in range(0, len(images), batch_size):
        predictions.extend(detector.detect_from_batch(images[i:i + batch_size]))
    
    results = []
    pady1, pady2, padx1, padx2 = [0, 10, 0, 0]
    
    for rect, image in zip(predictions, images):
        if rect is None:
            results.append([0, 0, image.shape[1], image.shape[0]])
        else:
            y1 = max(0, rect[1] - pady1)
            y2 = min(image.shape[0], rect[3] + pady2)
            x1 = max(0, rect[0] - padx1)
            x2 = min(image.shape[1], rect[2] + padx2)
            results.append([int(x1), int(y1), int(x2), int(y2)])
    
    boxes = get_smoothened_boxes(np.array(results), T=5)
    return boxes.astype(int)

def datagen(frames, mels, face_det_results, img_size=96):
    img_batch, mel_batch, frame_batch, coords_batch = [], [], [], []
    
    for i, m in enumerate(mels):
        idx = i % len(frames)
        frame_to_save = frames[idx].copy()
        face = frames[idx]
        coords = face_det_results[idx]
        
        face = face[coords[1]:coords[3], coords[0]:coords[2]]
        if face.shape[0] == 0 or face.shape[1] == 0:
            continue
            
        face = cv2.resize(face, (img_size, img_size))
        
        img_batch.append(face)
        mel_batch.append(m)
        frame_batch.append(frame_to_save)
        coords_batch.append(coords)
        
        if len(img_batch) >= 16:
            img_batch = np.asarray(img_batch)
            mel_batch = np.asarray(mel_batch)
            
            img_masked = img_batch.copy()
            img_masked[:, img_size//2:] = 0
            
            img_batch = np.concatenate((img_masked, img_batch), axis=3) / 255.
            mel_batch = np.reshape(mel_batch, [len(mel_batch), mel_batch.shape[1], 80, 1])
            
            yield img_batch, mel_batch, frame_batch, coords_batch
            img_batch, mel_batch, frame_batch, coords_batch = [], [], [], []
    
    if len(img_batch) > 0:
        img_batch = np.asarray(img_batch)
        mel_batch = np.asarray(mel_batch)
        
        img_masked = img_batch.copy()
        img_masked[:, img_size//2:] = 0
        
        img_batch = np.concatenate((img_masked, img_batch), axis=3) / 255.
        mel_batch = np.reshape(mel_batch, [len(mel_batch), mel_batch.shape[1], 80, 1])
        
        yield img_batch, mel_batch, frame_batch, coords_batch


# ============= ЯЧЕЙКА 5: Основная функция синтеза =============
def wav2lip_inference(face_path, audio_path, outfile):
    # Загружаем видео/изображение
    if face_path.endswith('.jpg') or face_path.endswith('.png'):
        full_frames = [cv2.imread(face_path)]
        fps = 25
    else:
        video_stream = cv2.VideoCapture(face_path)
        fps = video_stream.get(cv2.CAP_PROP_FPS)
        full_frames = []
        while True:
            ret, frame = video_stream.read()
            if not ret:
                break
            full_frames.append(frame)
        video_stream.release()
    
    print(f"Number of frames: {len(full_frames)}, FPS: {fps}")
    
    # Загружаем аудио
    if not audio_path.endswith('.wav'):
        temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
        command = f'ffmpeg -y -i {audio_path} -ar 16000 {temp_wav.name}'
        subprocess.call(command, shell=True)
        audio_path = temp_wav.name
    
    wav = audio.load_wav(audio_path, 16000)
    mel = audio.melspectrogram(wav)
    
    mel_chunks = []
    mel_idx_multiplier = 80./fps
    i = 0
    while True:
        start_idx = int(i * mel_idx_multiplier)
        if start_idx + 16 > len(mel[0]):
            mel_chunks.append(mel[:, len(mel[0]) - 16:])
            break
        mel_chunks.append(mel[:, start_idx : start_idx + 16])
        i += 1
    
    print(f"Length of mel chunks: {len(mel_chunks)}")
    
    # Дублируем кадры если нужно
    if len(full_frames) < len(mel_chunks):
        full_frames = full_frames * (len(mel_chunks) // len(full_frames) + 1)
    full_frames = full_frames[:len(mel_chunks)]
    
    # Детекция лиц
    face_det_results = face_detect(full_frames)
    
    # Генерация
    gen = datagen(full_frames, mel_chunks, face_det_results)
    
    frame_h, frame_w = full_frames[0].shape[:-1]
    out = cv2.VideoWriter(outfile, cv2.VideoWriter_fourcc(*'mp4v'), fps, (frame_w, frame_h))
    
    for img_batch, mel_batch, frames, coords in gen:
        img_batch = torch.FloatTensor(np.transpose(img_batch, (0, 3, 1, 2))).to(device)
        mel_batch = torch.FloatTensor(np.transpose(mel_batch, (0, 3, 1, 2))).to(device)
        
        with torch.no_grad():
            pred = wav2lip_model(mel_batch, img_batch)
        
        pred = pred.cpu().numpy().transpose(0, 2, 3, 1) * 255.
        
        for p, f, c in zip(pred, frames, coords):
            y1, y2, x1, x2 = c[1], c[3], c[0], c[2]
            p = cv2.resize(p.astype(np.uint8), (x2 - x1, y2 - y1))
            f[y1:y2, x1:x2] = p
            out.write(f)
    
    out.release()
    print(f"Video saved to: {outfile}")
    return outfile


# ============= ЯЧЕЙКА 6: Flask API Server =============
app = Flask(__name__)

@app.route('/run-wav2lip', methods=['POST'])
def run_wav2lip():
    try:
        # Получаем файлы
        face_file = request.files['face']
        audio_file = request.files['audio']
        
        # Сохраняем временно
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(face_file.filename)[1]) as face_temp:
            face_file.save(face_temp.name)
            face_path = face_temp.name
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(audio_file.filename)[1]) as audio_temp:
            audio_file.save(audio_temp.name)
            audio_path = audio_temp.name
        
        # Выходной файл
        output_path = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4').name
        
        # Запускаем синтез
        result = wav2lip_inference(face_path, audio_path, output_path)
        
        # Отправляем результат
        return send_file(result, mimetype='video/mp4')
        
    except Exception as e:
        return {'error': str(e)}, 500

@app.route('/health', methods=['GET'])
def health():
    return {'status': 'ok'}


# ============= ЯЧЕЙКА 7: Запуск сервера с ngrok =============
# Установи свой токен ngrok (получи на https://dashboard.ngrok.com/get-started/your-authtoken)
ngrok.set_auth_token("YOUR_NGROK_TOKEN")  # ЗАМЕНИ НА СВОЙ ТОКЕН!

public_url = ngrok.connect(5000)
print('=' * 50)
print('PUBLIC URL:', public_url)
print('=' * 50)
print('\nСкопируй этот URL и вставь в backend/app/colab_client.py')
print(f'COLAB_URL = "{public_url}/run-wav2lip"\n')

app.run(port=5000)