from aiogram import types
from database.models import get_user_stats, get_global_stats


async def cmd_stats(message: types.Message):
    user_id = message.from_user.id

    user_stats = await get_user_stats(user_id)

    if user_stats:
        score, total_questions, completed_at = user_stats
        percentage = (score / total_questions) * 100

        stats_message = (
            f"Ваша статистика:\n"
            f"Последний результат: {score}/{total_questions} ({percentage:.1f}%)\n"
            f"Дата прохождения: {completed_at[:10]}\n"
        )
    else:
        stats_message = "У вас пока нет результатов квиза. Пройдите квиз командой /quiz"

    await message.answer(stats_message)


async def cmd_leaderboard(message: types.Message):
    total_players, avg_score, best_player = await get_global_stats()

    leaderboard_message = "Общая статистика:\n"

    if total_players > 0:
        if best_player:
            username, best_score = best_player
            leaderboard_message += f"Лучший игрок: @{username} ({best_score:.1f}%)\n"

        leaderboard_message += f"Средний результат: {avg_score:.1f}%\n"
        leaderboard_message += f"Всего игроков: {total_players}"
    else:
        leaderboard_message += "Пока нет данных о прохождении квизов"

    await message.answer(leaderboard_message)
