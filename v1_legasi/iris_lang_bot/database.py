import sqlite3

DB_NAME = 'english_bot.db'


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Таблица данных пользователя
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS users
                   (
                       user_id
                       INTEGER
                       PRIMARY
                       KEY,
                       name
                       TEXT,
                       age
                       TEXT,
                       mentor
                       TEXT
                       DEFAULT
                       "Daphny",
                       status
                       TEXT,
                       level
                       TEXT
                       DEFAULT
                       "Beginner",
                       referred_by
                       INTEGER
                   )
                   """)

    # Таблица слов
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS words
                   (
                       id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       word
                       TEXT,
                       translation
                       TEXT,
                       level
                       TEXT
                       DEFAULT
                       'Beginner'
                   )
                   """)

    #  Таблица ТЕСТОВЫХ ВОПРОСОВ (единое название)
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS test_questions
                   (
                       id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       block_number
                       INTEGER,
                       question_text
                       TEXT,
                       option_a
                       TEXT,
                       option_b
                       TEXT,
                       option_c
                       TEXT,
                       option_d
                       TEXT,
                       correct_option
                       TEXT,
                       level_name
                       TEXT
                   )
                   """)

    # Таблица историй
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS stories
                   (
                       id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       title
                       TEXT
                       NOT
                       NULL,
                       content
                       TEXT
                       NOT
                       NULL,
                       translation
                       TEXT,
                       level
                       TEXT,
                       mentor
                       TEXT,
                       category
                       TEXT,
                       video_id
                       TEXT
                   )
                   """)

    # Таблица прочитанных историй
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS user_stories
                   (
                       user_id
                       INTEGER,
                       story_id
                       INTEGER,
                       read_at
                       TIMESTAMP
                       DEFAULT
                       CURRENT_TIMESTAMP,
                       PRIMARY
                       KEY
                   (
                       user_id,
                       story_id
                   )
                       )
                   """)

    conn.commit()
    conn.close()


# --- ФУНКЦИИ РАБОТЫ С ДАННЫМИ --

# сохрание данных пользователя

def save_user(user_id, name, age, mentor, status="user"):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()  # Исправлено: cursor вместо cusor
    cursor.execute("""
        INSERT OR REPLACE INTO users (user_id, name, age, mentor, status) 
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, name, age, mentor, status))
    conn.commit()
    conn.close()


def get_test_quation(block, q_index):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    # OFFSET позволяет пропустить N строк, чтобы взять следующую
    cursor.execute("""
                   SELECT *
                   FROM test_questions
                   WHERE block_number = ? LIMIT 1
                   OFFSET ?
                   """, (block, q_index))
    row = cursor.fetchone()
    conn.close()
    return row

#чтение истории
def mark_story_as_read(user_id, story_title):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM stories WHERE title = ?", (story_title,))
    story = cursor.fetchone()

    if story:
        # Исправлено: user_id вместо uer_id
        cursor.execute("""
                       INSERT
                       OR IGNORE INTO user_stories (user_id, story_id) 
            VALUES (?, ?)
                       """, (user_id, story[0]))
        conn.commit()
    conn.close()


def get_read_stories(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Исправлено: story_id вместо stories_id
    cursor.execute("""
                   SELECT s.title
                   FROM stories s
                            JOIN user_stories us ON s.id = us.story_id
                   WHERE us.user_id = ?
                   ORDER BY us.read_at DESC
                   """, (user_id,))
    stories = cursor.fetchall()
    conn.close()
    return [s[0] for s in stories]