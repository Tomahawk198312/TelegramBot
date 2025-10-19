from aiogram import types
from quiz.data import quiz_data
from handlers.quiz import get_question
from database.models import get_quiz_index, update_quiz_index, save_quiz_result

user_scores = {}


async def handle_answer(callback: types.CallbackQuery):
    chosen_option = callback.data.replace("answer:", "", 1)

    await callback.bot.edit_message_reply_markup(
        chat_id=callback.from_user.id,
        message_id=callback.message.message_id,
        reply_markup=None
    )

    current_question_index = await get_quiz_index(callback.from_user.id)
    correct_option = quiz_data[current_question_index]['options'][quiz_data[current_question_index]['correct_option']]

    user_id = callback.from_user.id
    if user_id not in user_scores:
        user_scores[user_id] = 0

    if chosen_option == correct_option:
        user_scores[user_id] += 1
        await callback.message.answer(f"Вы выбрали: {chosen_option}\nВерно!")
    else:
        await callback.message.answer(f"Вы выбрали: {chosen_option}\nНеправильно. Правильный ответ: {correct_option}")

    await handle_next_question(callback)


async def handle_next_question(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    current_question_index = await get_quiz_index(user_id)

    current_question_index += 1
    await update_quiz_index(user_id, current_question_index)

    if current_question_index < len(quiz_data):
        await get_question(callback.message, user_id)
    else:
        score = user_scores.get(user_id, 0)
        total_questions = len(quiz_data)
        username = callback.from_user.username or callback.from_user.first_name

        await save_quiz_result(user_id, username, score, total_questions)

        percentage = (score / total_questions) * 100
        result_message = (
            f"Квиз завершен!\n"
            f"Ваш результат: {score}/{total_questions} ({percentage:.1f}%)\n"
            f"\n"
            f"Чтобы посмотреть статистику, используйте команду /stats"
        )

        await callback.message.answer("Это был последний вопрос. Квиз завершен!")

        await callback.message.answer(result_message)

        if user_id in user_scores:
            del user_scores[user_id]
