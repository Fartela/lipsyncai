from flask import Flask, render_template, request, send_file, jsonify
import requests
import os
import tempfile

app = Flask(__name__)

# URL бэкенда
BACKEND_URL = "http://localhost:8000"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    try:
        # Получаем данные из формы
        image = request.files.get('image')
        text = request.form.get('text')
        audio = request.files.get('audio')
        
        if not image:
            return jsonify({'error': 'Image is required'}), 400
        
        # Определяем какой endpoint использовать
        if text:
            # Генерация из текста
            files = {'image': image}
            data = {'text': text}
            response = requests.post(
                f"{BACKEND_URL}/generate-from-text",
                files=files,
                data=data,
                timeout=300
            )
        elif audio:
            # Генерация из аудио
            files = {
                'image': image,
                'audio': audio
            }
            response = requests.post(
                f"{BACKEND_URL}/generate-from-audio",
                files=files,
                timeout=300
            )
        else:
            return jsonify({'error': 'Either text or audio is required'}), 400
        
        # Проверяем ответ
        if response.status_code == 200:
            # Сохраняем видео временно
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
            temp_file.write(response.content)
            temp_file.close()
            
            return send_file(
                temp_file.name,
                mimetype='video/mp4',
                as_attachment=True,
                download_name='result.mp4'
            )
        else:
            return jsonify({'error': f'Backend error: {response.text}'}), 500
            
    except requests.exceptions.ConnectionError:
        return jsonify({
            'error': 'Cannot connect to backend. Make sure backend is running on port 8000'
        }), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    return {'status': 'ok'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)