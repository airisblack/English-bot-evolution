import sqlite3
# Предполагаем, что файлы с данными лежат в папке data_content
from data_content.stories_content import STORIES_DATA
from data_content.words_content import WORDS_DATA
from data_content.alphabet_content import ALPHABET_DATA

def sync_data():
    conn = sqlite3.connect("english_bot.db")
    cursor = conn.cursor()

    # (Код создания таблиц оставляем — он верный)
    # ...

    # --- ЗАГРУЗКА АЛФАВИТА ---
    for item in ALPHABET_DATA:
        cursor.execute("SELECT id FROM alphabet WHERE letter = ?", (item["letter"],))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO alphabet (letter, transcription, example) VALUES (?, ?, ?)",
                           (item["letter"], item["transcription"], item["example"]))
    print("✅ Алфавит синхронизирован")

    # --- ЗАГРУЗКА СЛОВ ---
    for item in WORDS_DATA:
        cursor.execute("SELECT id FROM words WHERE word = ?", (item["word"],))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO words (word, translation, level) VALUES (?, ?, ?)",
                           (item["word"], item["translation"], item["level"]))
    print("✅ Слова синхронизированы")

    # --- ЗАГРУЗКА ИСТОРИЙ ---
    for item in STORIES_DATA:
        cursor.execute("SELECT id FROM stories WHERE title = ?", (item["title"],))
        if not cursor.fetchone():
            # ИСПОЛЬЗУЕМ .get() С КРУГЛЫМИ СКОБКАМИ
            cursor.execute("""
                INSERT INTO stories (title, content, translation, level, mentor, video_id, category) 
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    item["title"],
                    item["content"],
                    item.get("translation"),
                    item.get("level"),
                    item.get("mentor"),
                    item.get("video_id"),
                    item.get("category", "general") # Корректное значение по умолчанию
                )
            )
    print("✅ Истории синхронизированы")

    conn.commit()
    conn.close()
    print("\n🚀 База данных в актуальном состоянии!")

# ИСПРАВЛЕНО: Правильная точка входа
if __name__ == "__main__":
    sync_data()

