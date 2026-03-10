import sqlite3

from aiogram.types import User, user


#создаем или открываем базу данных

def init_db():
    conn = sqlite3.connect('english_bot.db')
    cur = conn.cursor()
    #таблица для пользователей
    conn.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        name TEXT,
        age INTEGER,
        level TEXT DEFAULT  'NONE',
        mentor TEXT DEFAULT  'NONE',
        xp INTEGER DEFAULT 0,
        reminder_time TEXT,
        referrend_by INTEGER            )''')
    #таблица для историй
    conn.execute('''CREATE TABLE IF NOT EXISTS stories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    mentor_id TEXT,
    level TEXT, 
    title TEXT,
    text TEXT,
    translation TEXT, 
    video_id TEXT)''')

    conn.commit()
    conn.close()
    print("База данных готова к работе!")


def add_user(user_id, name, age, level, mentor,referrend_by=None):
    conn = sqlite3.connect('english_bot.db')
    cur = conn.cursor()

    cur.execute('''INSERT OR IGNORE INTO users (user_id, name, age, level, mentor, xp, reminder_time, referrend_by) VALUES (?, ?, ?, ?, ?, 0, '18.00',?)''', (user_id, name, age, level, mentor, referrend_by))
    conn.commit()
    conn.close()

#функция которая достает все данные пользователя
def get_user_info(user_id):
    conn = sqlite3.connect('english_bot.db')
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user_data = cur.fetchone()
    conn.close()
    return user_data

#функция которая достает ментора из бд
def user_mentor(user_id):
    conn = sqlite3.connect('english_bot.db')
    cur = conn.cursor()

    try:
        cur.execute("SELECT mentor FROM users WHERE user_id = ?", (user_id,))
        result = cur.fetchone()
        #проверяем нашли ли мы что-то
        if result:
            return result[0]
        else:
            return None #если пользователя нет в базе

    except sqlite3.Error as e:
        print(f"Ошибка при получении ментора: {e}")
        return None
    finally:
        conn.close()

#функция которая проверяет есть ли человек в базе или первый раз зашел
def user_exists(user_id):
    conn = sqlite3.connect('english_bot.db')
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
    result = cur.fetchone()
    conn.close()
    return result is not None

#функция для добавления опыта пользователю
def add_xp(user_id, amount):
    conn = sqlite3.connect('english_bot.db')
    cur = conn.cursor()
    cur.execute("UPDATE users SET xp = xp + ? WHERE user_id = ?", (user_id, amount))
    conn.commit()
    conn.close()


if __name__ == '__main__':
    init_db()