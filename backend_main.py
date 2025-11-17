from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import tempfile
from typing import Optional

from .tts import text_to_speech
from .colab_client import send_to_colab
from .utils import save_upload_file

app = FastAPI(title="Wav2Lip Backend API")

# CORS настройки
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "message": "Wav2Lip Backend API", 
        "endpoints": ["/generate-from-text", "/generate-from-audio"]
    }

@app.post("/generate-from-text")
async def generate_from_text(
    image: UploadFile = File(...),
    text: str = Form(...)
):
    """
    Генерирует lip-sync видео из изображения и текста
    1. Конвертирует текст в аудио (TTS)
    2. Отправляет изображение и аудио в Colab для генерации
    """
    try:
        # Сохраняем изображение
        image_path = save_upload_file(image, suffix=".jpg")
        
        # Генерируем аудио из текста
        print(f"Generating speech from text: {text[:50]}...")
        audio_path = text_to_speech(text)
        
        # Отправляем в Colab
        print("Sending to Colab for Wav2Lip processing...")
        video_path = send_to_colab(image_path, audio_path)
        
        # Возвращаем видео
        return FileResponse(
            video_path, 
            media_type="video/mp4",
            filename="output.mp4"
        )
        
    except Exception as e:
        return {"error": str(e)}, 500

@app.post("/generate-from-audio")
async def generate_from_audio(
    image: UploadFile = File(...),
    audio: UploadFile = File(...)
):
    """
    Генерирует lip-sync видео из изображения и аудио файла
    """
    try:
        # Сохраняем файлы
        image_path = save_upload_file(image, suffix=".jpg")
        audio_path = save_upload_file(audio, suffix=".wav")
        
        # Отправляем в Colab
        print("Sending to Colab for Wav2Lip processing...")
        video_path = send_to_colab(image_path, audio_path)
        
        # Возвращаем видео
        return FileResponse(
            video_path,
            media_type="video/mp4", 
            filename="output.mp4"
        )
        
    except Exception as e:
        return {"error": str(e)}, 500

@app.get("/health")
def health_check():
    return {"status": "ok"}