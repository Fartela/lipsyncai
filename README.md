# lipsyncai
# 🎯 Полная инструкция по установке AI Lip-Sync Generator

## 📁 Структура проекта

Создай следующую структуру папок:

```
wave-motion/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── tts.py
│   │   ├── colab_client.py
│   │   └── utils.py
│   └── requirements.txt
│
└── frontend/
    ├── app.py
    └── templates/
        └── index.html
```

## 🚀 Шаг 1: Создание проекта

```bash
# Создай папку проекта
mkdir wave-motion
cd wave-motion

# Создай структуру backend
mkdir -p backend/app
cd backend/app
touch __init__.py main.py tts.py colab_client.py utils.py
cd ..
touch requirements.txt

# Создай структуру frontend
cd ..
mkdir -p frontend/templates
cd frontend
touch app.py
cd templates
touch index.html
cd ../..
```

## 📝 Шаг 2: Скопируй все файлы

Теперь скопируй содержимое файлов из артефактов выше в соответствующие файлы:

1. **backend/requirements.txt** - из артефакта "backend/requirements.txt"
2. **backend/app/__init__.py** - из артефакта "backend/app/__init__.py"
3. **backend/app/main.py** - из артефакта "backend/app/main.py"
4. **backend/app/tts.py** - из артефакта "backend/app/tts.py"
5. **backend/app/colab_client.py** - из артефакта "backend/app/colab_client.py"
6. **backend/app/utils.py** - из артефакта "backend/app/utils.py"
7. **frontend/app.py** - из артефакта "frontend/app.py"
8. **frontend/templates/index.html** - из артефакта "frontend/templates/index.html"

## 🔧 Шаг 3: Настройка Google Colab

1. Открой [Google Colab](https://colab.research.google.com/)
2. Создай новый notebook
3. Скопируй код из артефакта "Google Colab - Wav2Lip Inference Server"
4. **ВАЖНО:** Получи ngrok токен:
   - Зарегистрируйся на [ngrok.com](https://dashboard.ngrok.com/signup)
   - Получи токен на [https://dashboard.ngrok.com/get-started/your-authtoken](https://dashboard.ngrok.com/get-started/your-authtoken)
   - Вставь токен в ячейку 7 вместо `"YOUR_NGROK_TOKEN"`

5. Запусти все ячейки по порядку (Runtime → Run all)
6. В последней ячейке ты увидишь PUBLIC URL, например:
   ```
   PUBLIC URL: http://1234-abcd-5678.ngrok-free.app
   ```
7. **СКОПИРУЙ ЭТОТ URL!**

## 🔌 Шаг 4: Настройка Backend

```bash
cd wave-motion/backend

# Создай виртуальное окружение
python -m venv .venv

# Активируй его
# Linux/Mac:
source .venv/bin/activate
# Windows:
# .venv\Scripts\activate

# Установи зависимости
pip install -r requirements.txt
```

**ВАЖНО:** Открой файл `backend/app/colab_client.py` и замени URL:

```python
# Замени это:
COLAB_URL = "http://YOUR-NGROK-URL.ngrok-free.app/run-wav2lip"

# На твой URL из Colab:
COLAB_URL = "http://1234-abcd-5678.ngrok-free.app/run-wav2lip"
```

Запусти backend:

```bash
uvicorn app.main:app --reload --port 8000
```

Backend запустится на `http://localhost:8000`

## 🎨 Шаг 5: Настройка Frontend

Открой **НОВЫЙ** терминал:

```bash
cd wave-motion/frontend

# Установи Flask
pip install flask requests

# Запусти frontend
python app.py
```

Frontend запустится на `http://localhost:5000`

## ✅ Шаг 6: Проверка

1. **Colab работает?** - Проверь что в Colab последняя ячейка выводит ngrok URL
2. **Backend работает?** - Открой http://localhost:8000/docs
3. **Frontend работает?** - Открой http://localhost:5000

## 🎬 Шаг 7: Использование

1. Открой http://localhost:5000 в браузере
2. Выбери вкладку:
   - **Text to Video** - загрузи фото + введи текст
   - **Audio to Video** - загрузи фото + загрузи аудио
3. Нажми "Generate Video"
4. Дождись результата (2-5 минут)
5. Скачай готовое видео

## ⚠️ Возможные проблемы

### 1. "Cannot connect to Colab"
- Проверь что Colab notebook запущен
- Проверь что URL правильный в `colab_client.py`
- Перезапусти Colab и обнови URL

### 2. "ffmpeg not found" (для pydub)
```bash
# Ubuntu/Debian:
sudo apt-get install ffmpeg

# Mac:
brew install ffmpeg

# Windows: скачай с ffmpeg.org
```

### 3. Порт уже занят
```bash
# Измени порт
uvicorn app.main:app --reload --port 8001
```

### 4. Colab отключается
- Бесплатный Colab отключается через 90 минут
- Перезапусти notebook и обнови URL в backend

## 🎯 Итоговая схема

```
Браузер (localhost:5000)
    ↓
Flask Frontend
    ↓
FastAPI Backend (localhost:8000)
    ↓
Google Colab + ngrok (GPU)
    ↓
Результат: Видео с синхронизированными губами
```

## 📦 Что у тебя должно быть запущено:

1. ✅ Google Colab notebook (все ячейки выполнены)
2. ✅ Backend терминал (`uvicorn app.main:app --reload --port 8000`)
3. ✅ Frontend терминал (`python app.py`)

Все три компонента должны работать одновременно!

## 💡 Советы

- Используй фронтальные фото лиц для лучшего результата
- Текст на английском работает лучше (gTTS)
- Первая генерация может занять 3-5 минут
- Сохрани ngrok URL - он меняется при перезапуске Colab

---

**Готово!** Теперь у тебя полностью рабочий проект AI Lip-Sync Generator! 🎉
