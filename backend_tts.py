from gtts import gTTS
import tempfile
import os

def text_to_speech(text: str, lang: str = 'en') -> str:
    """
    Конвертирует текст в речь используя Google TTS
    
    Args:
        text: Текст для озвучивания
        lang: Язык (по умолчанию 'en')
    
    Returns:
        Путь к созданному аудио файлу
    """
    try:
        # Создаем временный файл
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        output_path = temp_file.name
        temp_file.close()
        
        # Генерируем речь
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(output_path)
        
        print(f"TTS audio saved to: {output_path}")
        return output_path
        
    except Exception as e:
        raise Exception(f"Error in text_to_speech: {str(e)}")