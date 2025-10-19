import asyncio
import logging

from aiogram import F
from aiogram import Bot, Dispatcher
from aiogram.filters.command import Command

from config import API_TOKEN
from handlers.quiz import cmd_quiz
from handlers.start import cmd_start
from database.models import create_table
from handlers.callbacks import handle_answer
from handlers.stats import cmd_stats, cmd_leaderboard

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()


def register_handlers():
    dp.message.register(cmd_start, Command("start"))
    dp.message.register(cmd_quiz, F.text == "Начать игру")
    dp.message.register(cmd_quiz, Command("quiz"))
    dp.message.register(cmd_stats, Command("stats"))
    dp.message.register(cmd_leaderboard, Command("leaderboard"))
    dp.callback_query.register(handle_answer, F.data.startswith("answer:"))


async def main():
    await create_table()
    register_handlers()

    try:
        await dp.start_polling(bot)
    except Exception as e:
        logging.error(f"Ошибка при запуске бота: {e}")


if __name__ == "__main__":
    asyncio.run(main())