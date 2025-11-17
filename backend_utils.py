from fastapi import UploadFile
import tempfile
import os
import shutil

def save_upload_file(upload_file: UploadFile, suffix: str = "") -> str:
    """
    Сохраняет загруженный файл во временную директорию
    
    Args:
        upload_file: FastAPI UploadFile объект
        suffix: Расширение файла (например, '.jpg')
    
    Returns:
        Путь к сохраненному файлу
    """
    try:
        # Создаем временный файл
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        temp_path = temp_file.name
        
        # Копируем содержимое
        with temp_file as f:
            shutil.copyfileobj(upload_file.file, f)
        
        print(f"File saved to: {temp_path}")
        return temp_path
        
    except Exception as e:
        raise Exception(f"Error saving file: {str(e)}")
    finally:
        upload_file.file.close()

def cleanup_temp_files(*file_paths):
    """
    Удаляет временные файлы
    """
    for path in file_paths:
        try:
            if os.path.exists(path):
                os.remove(path)
                print(f"Cleaned up: {path}")
        except Exception as e:
            print(f"Error cleaning up {path}: {e}")