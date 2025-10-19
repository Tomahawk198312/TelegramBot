import aiosqlite
from config import DB_NAME


async def create_table():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''CREATE TABLE IF NOT EXISTS quiz_state (
            user_id INTEGER PRIMARY KEY, 
            question_index INTEGER
        )''')

        await db.execute('''CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            score INTEGER,
            total_questions INTEGER,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES quiz_state (user_id)
        )''')
        await db.commit()


async def get_quiz_index(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute('SELECT question_index FROM quiz_state WHERE user_id = ?', (user_id,)) as cursor:
            results = await cursor.fetchone()
            return results[0] if results else 0


async def update_quiz_index(user_id, index):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('INSERT OR REPLACE INTO quiz_state (user_id, question_index) VALUES (?, ?)', (user_id, index))
        await db.commit()


async def save_quiz_result(user_id, username, score, total_questions):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('DELETE FROM quiz_results WHERE user_id = ?', (user_id,))
        await db.execute(
            'INSERT INTO quiz_results (user_id, username, score, total_questions) VALUES (?, ?, ?, ?)',
            (user_id, username, score, total_questions)
        )
        await db.commit()


async def get_user_stats(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute(
                'SELECT score, total_questions, completed_at FROM quiz_results WHERE user_id = ? ORDER BY completed_at DESC LIMIT 1',
                (user_id,)
        ) as cursor:
            return await cursor.fetchone()


async def get_global_stats():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute('SELECT COUNT(DISTINCT user_id) FROM quiz_results') as cursor:
            total_players = (await cursor.fetchone())[0]

        async with db.execute('SELECT AVG(score * 100.0 / total_questions) FROM quiz_results') as cursor:
            avg_score = (await cursor.fetchone())[0] or 0

        async with db.execute('''
            SELECT username, MAX(score * 100.0 / total_questions) 
            FROM quiz_results 
            GROUP BY user_id 
            ORDER BY 2 DESC 
            LIMIT 1
        ''') as cursor:
            best_player = await cursor.fetchone()

        return total_players, avg_score, best_player
