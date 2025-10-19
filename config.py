import os
from dotenv import load_dotenv

load_dotenv()

API_TOKEN = os.getenv('API_TOKEN')
DB_NAME = 'quiz_bot.db'

if not API_TOKEN:
    raise ValueError("API_TOKEN не найден. Создайте файл .env с вашим токеном")