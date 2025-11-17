import requests
import tempfile

# ЗАМЕНИ ЭТОТ URL НА ТВОЙ NGROK URL ИЗ COLAB!
COLAB_URL = "http://YOUR-NGROK-URL.ngrok-free.app/run-wav2lip"

def send_to_colab(face_path: str, audio_path: str) -> str:
    """
    Отправляет изображение и аудио в Colab для Wav2Lip обработки
    
    Args:
        face_path: Путь к изображению лица
        audio_path: Путь к аудио файлу
    
    Returns:
        Путь к сгенерированному видео
    """
    try:
        # Проверяем URL
        if "YOUR-NGROK-URL" in COLAB_URL:
            raise Exception(
                "ОШИБКА: Ты забыл заменить COLAB_URL в colab_client.py!\n"
                "Запусти Google Colab notebook, получи ngrok URL и вставь его сюда."
            )
        
        # Открываем файлы
        with open(face_path, 'rb') as face_file, open(audio_path, 'rb') as audio_file:
            files = {
                'face': face_file,
                'audio': audio_file
            }
            
            print(f"Sending request to Colab: {COLAB_URL}")
            
            # Отправляем POST запрос
            response = requests.post(
                COLAB_URL,
                files=files,
                timeout=300  # 5 минут таймаут
            )
            
            if response.status_code == 200:
                # Сохраняем результат
                output_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                output_file.write(response.content)
                output_file.close()
                
                print(f"Video received and saved to: {output_file.name}")
                return output_file.name
            else:
                raise Exception(f"Colab returned error: {response.status_code} - {response.text}")
                
    except requests.exceptions.Timeout:
        raise Exception("Colab request timed out. Check if Colab is still running.")
    except requests.exceptions.ConnectionError:
        raise Exception(
            "Cannot connect to Colab. Убедись что:\n"
            "1. Google Colab notebook запущен\n"
            "2. ngrok URL правильный\n"
            "3. URL обновлен в COLAB_URL"
        )
    except Exception as e:
        raise Exception(f"Error sending to Colab: {str(e)}")