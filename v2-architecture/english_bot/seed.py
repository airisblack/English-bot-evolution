import  sqlite3
import os
from content.stories import STORIES

#создаем функцию загрузки историй
def seed_stories():
    #проверяем есть ли файл в базе, если нет создаем
    dp_path = "english_bot.db"

    try:
        conn = sqlite3.connect(dp_path)
        cursor = conn.cursor()

        #очищаем базу
        cursor.execute("DELETE FROM stories")

        for story in STORIES:
            cursor.execute("""INSERT INTO stories (category, mentor_id, level, title, text, translation, video_id) VALUES (?,?,?,?,?,?,?)""",(
                story["category"],
                story["mentor_id"],
                story["level"],
                story["title"],
                story["text"],
                story["translation"],
                story.get("video_id")

            ))
        conn.commit()
        conn.close()
        print(f"Успех! загружено историй: {len(STORIES)}")

    except Exception as e:
        print(f"Ошибка при заполнении базы {e}")

if __name__ == "__main__":
    seed_stories()