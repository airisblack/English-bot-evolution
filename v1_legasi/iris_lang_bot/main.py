import asyncio
import logging
import sqlite3
from ftplib import all_errors
from idlelib.window import add_windows_to_menu
from pyexpat.errors import messages

from aiogram import Bot, Dispatcher, types, F
from aiogram.types import Message, FSInputFile, ReplyKeyboardMarkup, CallbackQuery, ReplyKeyboardRemove, User
from aiogram.filters import Command, CommandObject
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.state import  State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.utils.deep_linking import create_deep_link, create_start_link
from aiogram.utils.payload import decode_payload
from pydantic.v1 import compiled

from config import TOKEN
from database import  init_db, get_test_quation, get_story_for_user, mark_story_as_read, get_read_stories

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

class Survey(StatesGroup):
    name = State()
    age  = State()
    english_experience = State()  # учил ли английский

class LessonStates(StatesGroup):
    waiting_for_translation = State()
    taking_test = State()

#функции сохранения данных
def save_user(user_id, name, age, mentor, status):
    conn = sqlite3.connect("english_bot.db")
    cursor = conn.cursor()
    cursor.execute("""
                    INSERT INTO users (user_id, name, age, mentor, status) VALUES (?, ?, ?, ?, ?)""",
                   (user_id, name, age, mentor, status)),
    conn.commit()
    conn.close()

def get_user(user_id):
    conn = sqlite3.connect("english_bot.db")
    cursor = conn.cursor()
    cursor.execute('SELECT name, age, mentor, status FROM users WHERE user_id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user

#меню для новых пользователей
def get_start_keyboard():
    builder = InlineKeyboardBuilder()
    builder.add(types.InlineKeyboardButton(text="Выбор наставника ", callback_data="show_mentors"))
    return builder.as_markup()

#Меню для зарегестрированных пользователей
def get_registered_menu():
    builder = InlineKeyboardBuilder()
    builder.add(types.InlineKeyboardButton(text="К занятиям", callback_data="go_to_lessons"))
    builder.add(types.InlineKeyboardButton(text="Личный кабинет 👤", callback_data="my_profile"))
    builder.adjust(1)
    return builder.as_markup()



#функция выбора наставника
def get_mentor_keyboard():
    builder = InlineKeyboardBuilder()
    #добавляем кнопки выбор наставника
    builder.add(
        types.InlineKeyboardButton(text="Daphny", callback_data="mentor_daphny"),
        types.InlineKeyboardButton(text="Axel", callback_data="mentor_axel"),
        types.InlineKeyboardButton(text="Airis", callback_data="mentor_airis"),
        types.InlineKeyboardButton(text="Lucas and Elliot", callback_data="mentor_lucas_and_elliot")
    )
    builder.adjust(1)
    return builder.as_markup()

#функция личного кабинета
def get_profile_keyboard():
    builder = InlineKeyboardBuilder()
    builder.add(types.InlineKeyboardButton(text="К занятиям!", callback_data="go_to_lessons"))
    builder.add(types.InlineKeyboardButton(text="Мой прогресс 📈", callback_data="show_progress"))
    builder.add(types.InlineKeyboardButton(text="Пригласить друга 👥", callback_data="invite_friend"))
    builder.add(types.InlineKeyboardButton(text="Сменить наставника", callback_data="change_mentor"))
    builder.add(types.InlineKeyboardButton(text="Назад в меню 🏠", callback_data="main_menu"))
    builder.adjust(1)
    return builder.as_markup()

def get_lessons_keyboard():
    builder = InlineKeyboardBuilder()
    builder.add(types.InlineKeyboardButton(text="Учить слова", callback_data="learn_words"))
    builder.add(types.InlineKeyboardButton(text="Читать историю", callback_data="read_story"))
    builder.add(types.InlineKeyboardButton(text="Твоя грамматика", callback_data="your_grammar"))
    builder.adjust(1)
    return builder.as_markup()

#кнопка возврата в меню
def get_back_to_menu_keyboard():
    builder = InlineKeyboardBuilder()
    builder.add(types.InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="main_menu"))
    return builder.as_markup()

#кнопка возвращающая в личный кабинет
def get_survey_finish_menu():
    builder = InlineKeyboardBuilder()
    builder.add(types.InlineKeyboardButton(text= "В личный кабинет 👤", callback_data="my_profile"))
    return builder.as_markup()

#кнопки для прохождения тестирования
def get_test_choice_keyboard():
    builder = InlineKeyboardBuilder()
    builder.buttons(text="Пройти тест", callback_data="start_test")
    builder.buttons(text="Начать обучение с нуля", callback_data="start_from_zero" )
    builder.adjust(1)
    return builder.as_markup()

#Функция тестирования
async def run_test_sequence(message: Message, state: FSMContext, q_in_block: int =1):
    data = await state.get_data()
    cur_block = data.get("current_block", 1)
    q_data = get_test_quation(cur_block, q_in_block)

    if q_data and q_in_block <= 10:
        await state.update_data(current_quation=q_in_block)
        await state.update_data(correct_answer_letter=q_data["correct_option"])
        await state.set_state(LessonStates.taking_test)
        markup = get_option_keyboard(q_data["opion_a"], q_data["opion_b"], q_data["opion_c"], q_data("opion_d"))

        text = f"<b> {current_block} {q_in_block}/20</b>\n\n {q_data["quation_text"]}"

        if isinstance(message, types.Message):
            await message.answer(text, reply_markup=markup, parse_mode="HTML")
        else:
            await message.edit_text(text, reply_markup=markup, parse_mode="HTML")
    else:
        await process_block_completion(messages, state)




#кнопки тестирования
def get_option_keyboard(a, b, c = None, d = None):
    builder = InlineKeyboardBuilder()
    builder.button(text=f"A {a}", callback_data="ans_A")
    builder.button(text=f"B {b}", callback_data="ans_B")
    if c:
        builder.button(text=f"C {c}", callback_data="ans_C")
    if d:
        builder.button(text=f"D {d}", callback_data="ans_D")
    builder.adjust(1)
    return builder.as_markup()



#приветствие
@dp.message(Command("start"))
async def start_handler(message: types.Message, command: CommandObject):
    user_id = message.from_user.id
    user = get_user(user_id)
    photo = FSInputFile("image/team/english_team.jpg")
    if not user and command.args:
        try:
            referrer_id = decode_payload(command.args)
            await state.update_data(referrer_id=referrer_id)
        except:
            pass
    if user:
        await message.answer_photo(photo=photo, caption = "C возращением! Рады тебя видеть.❤️‍🔥", reply_markup=get_survey_finish_menu())

    else:
        await message.answer_photo(
            photo=photo,
            caption=f"Добро пожаловать! Выбери своего наставника, чтобы начать путь.",
            reply_markup=get_start_keyboard(),

        )


#обработчик главного меню
@dp.callback_query(F.data == "show_mentors")
async def show_mentors_list(callback: types.CallbackQuery):
    user = get_user(callback.from_user.id)

    if user:
        photo = FSInputFile("image/team/show_mentor.jpg")
        await callback.message.answer_photo( photo=photo, caption = "Ты уже в команде!", show_alert=True)
    else:
        photo = FSInputFile("image/team/show_mentor.jpg")
        await callback.message.answer_photo(
            photo=photo,
            caption = "Выбери наставника, который поможет тебе в обучении: ",
            reply_markup = get_mentor_keyboard()
        )
    await callback.answer()

#обработчик личного кабинета
@dp.callback_query(F.data == "my_profile")
async def show_profile(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.delete()
    user = get_user(callback.from_user.id)
    video = FSInputFile("image/profile_bg.mp4")
    if not user:
        await callback.message.answer_video(
            video=video, caption = "Твой профиль пока пуст\n Сначала выбери наставника и пройди опрос!",
            reply_markup=get_start_keyboard(),
            )
    else:
        name, age, mentor, status = user
        await callback.message.answer_video(
            video=video,
            caption = (
            f"Твой профиль:\n\n"
            f"Имя: {name}\n"
            f"Наставник {mentor}\n\n"
            f"Рад тебя снова видеть!"
             ),
            reply_markup=get_profile_keyboard(),
        )
    await callback.answer()



#отправляем меню с наставниками
@dp.callback_query(F.data == "mentor_airis")
async def send_airis_vidio(callback: types.CallbackQuery, state: FSMContext):
    user_data = await state.get_data()
    await state.update_data(chosen_mentor = "Airis")
    video = FSInputFile("image/airis/airis_greeting.mp4")
    await callback.message.answer_video( video = video, caption = "Вы выбрали Айрис")
    user_name = user_data.get("user_name")
    if user_name:

        save_user(callback.from_user.id, user_name, user_data.get("user_age"), "Airis", status)
        await  callback.message.answer("Наставник успешно изменен!", reply_markup=get_profile_keyboard())
    else:
        await callback.message.answer("Прежде чем начать, давай познакомимся. Как тебя зовут? ")
        await state.set_state(Survey.name)
        await callback.answer()

@dp.callback_query(F.data == "mentor_axel")
async def send_pavel_vidio(callback: types.CallbackQuery, state: FSMContext):
    user_data = await state.get_data()
    await state.update_data(chosen_mentor="Axel")
    video = FSInputFile("image/axel/axel_greeting.mp4")
    await callback.message.answer_video( video = video, caption = "Вы выбрали Акселя")
    user_name = user_data.get("user_name")
    if user_name:
        save_user(callback.from_user.id, user_name, user_data.get("user_age"), "Axel", status="user")
        await  callback.message.answer("Наставник успешно изменен!", reply_markup=get_profile_keyboard())
    else:
        await callback.message.answer("Прежде чем начать, давай познакомимся. Как тебя зовут? ")
        await state.set_state(Survey.name)
        await callback.answer()

@dp.callback_query(F.data == "mentor_daphny")
async def send_dafna_vidio(callback: types.CallbackQuery, state: FSMContext):
    user_data = await state.get_data()
    await state.update_data(chosen_mentor="Daphny")
    user_name = user_data.get("user_name")
    video = FSInputFile("image/daphny/dafna_greeting.mp4")
    await callback.message.answer_video( video = video, caption = "Вы выбрали Дафни")
    if user_name:
        save_user(callback.from_user.id, user_data.get("user_name"), user_data.get("user_age"), "Daphny", status)
        await  callback.message.answer("Наставник успешно изменен!", reply_markup=get_profile_keyboard())
    else:
        await callback.message.answer("Прежде чем начать, давай познакомимся. Как тебя зовут? ")
        await state.set_state(Survey.name)
        await callback.answer()

@dp.callback_query(F.data == "mentor_lucas_and_elliot")
async def send_pavel_vidio(callback: types.CallbackQuery, state: FSMContext):
    user_data = await state.get_data()
    await state.update_data(chosen_mentor="Lucas_and_elliot")
    video = FSInputFile("image/eleot_lukas/eleot_lukas_greeting.mp4")
    await callback.message.answer_video( video = video, caption = "Вы выбрали Лукаса и Элиота")
    user_name = user_data.get("user_name")
    if user_name:
        save_user(callback.from_user.id, user_name, user_data.get("user_age"), "Lucas and Elliot", status)
        await  callback.message.answer("Наставник успешно изменен!", reply_markup=get_profile_keyboard())
    else:
        await callback.message.answer("Прежде чем начать, давай познакомимся. Как тебя зовут? ")
        await state.set_state(Survey.name)
        await callback.answer()

#опрашиваем пользователя
@dp.message(Command('survey'))
async def start_handler(message: types.Message, state: FSMContext):
    await message.answer("Как тебя зовут?")
    await state.set_state(Survey.name)

@dp.message(Survey.name)
async def process_name(message: types.Message, state: FSMContext):
    user_name = message.text
    await state.update_data(user_name=user_name) #сохраняем имя
    await message.answer(f"Приятно познакомиться, {user_name}! А сколько тебе лет?")
    await state.set_state(Survey.age)

@dp.message(Survey.age)
async def process_age(message: types.Message, state: FSMContext):
    if message.text.isdigit():
        await state.update_data(user_age=message.text) #сохраняем возраст
        builder = InlineKeyboardBuilder()
        builder.add(
            types.InlineKeyboardButton(text = "Да, учил(а)", callback_data="eng_yes"),
            types.InlineKeyboardButton(text="Нет, я новичок", callback_data="eng_no")
        )
        await message.answer("Понял! И последний вопрос: ты раньше учил(а) английский?",
                reply_markup= builder.as_markup())
        await state.set_state(Survey.english_experience)
    else:
        await message.answer("Пожалуйста введите возраст цифрами (например 25).")

@dp.callback_query(Survey.english_experience)
async def process_experience(callback: types.CallbackQuery, state: FSMContext):
    if callback.data == "eng_no":
        status = "Beginner"
        user_data = await state.get_data()
        # Сохраняем пользователя
        save_user(
            callback.from_user.id,
            user_data.get("user_name"),
            user_data.get("user_age"),
            user_data.get("chosen_mentor"),
            status
        )
        await callback.message.answer(
            f"Понял! Начнем с азов. Твой уровень: {status}",
            reply_markup=get_registered_menu()
        )
        await state.clear()
    elif callback.data == "eng_yes":
        await callback.message.answer(
            "Раз у тебя уже есть база, давай определим твой уровень!",
            reply_markup=get_test_choice_keyboard()
        )
    await callback.answer()

#обработчик кнопок тестирования
@dp.callback_query(F.data == "start_from_zero")
async def process_strat_zero(callback: types.CallbackQuery, state: FSMContext):
    status = "Beginner"
    user_data = await state.get_data()

    save_user(callback.from_user.id, user_data.get("user_name"), user_data.get("user_age"), user_data.get("chosen_mentor"), status)
    await callback.message.answer("Хорошо, начнем с нуля! Твой уровень: Beginner", reply_markup=get_registered_menu())
    await state.clear()
    await callback.answer()

#функция обработки теста


#функция обработки кнопки читать историю
@dp.callback_query(F.data == "read_story")
async def show_mentor_story(callback: types.CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    story_data, mentors_name = get_story_for_user(user_id, category = "general")
    #добавляем новые кнопки
    if story_data:
        title, content, translation, video_id  = story_data
        caption_text = f"<b>{title}</b>\n\n{content}"
        from aiogram.utils.keyboard import InlineKeyboardButton
        builder = InlineKeyboardBuilder()
        builder.button(text="Следующая история", callback_data="read_story")
        builder.button(text=" Личный кабинет 👤", callback_data="my_profile")
        builder.adjust(1)

        if video_id:
            await callback.message.answer_video(video=video_id, caption= caption_text, reply_markup=builder.as_markup(), parse_mode="HTML")
            mark_story_as_read(user_id, title)
            await callback.message.delete()

        else:
            await callback.message.edit_text(caption_text, reply_markup=builder.as_markup(), parse_mode="HTML")





#обработчик кнопки назад в меню
@dp.callback_query(F.data == "main_menu")
async def back_to_main_menu(callback: types.CallbackQuery, state: FSMContext):
    photo = FSInputFile("image/team/show_mentor.jpg")
    await callback.message.delete()
    await callback.message.answer_photo(photo=photo, caption ="Вы вернулись в главное меню 🏠", reply_markup=get_registered_menu())
    await callback.answer()

#обработчик кнопки смена наставника
@dp.callback_query(F.data == "change_mentor")
async def change_mentor(callback: types.CallbackQuery, state: FSMContext):
    photo = FSInputFile("image/team/english_team.jpg")
    await callback.message.delete()
    await callback.message.answer(text = "Выбери нового наставника: ", reply_markup=get_mentor_keyboard())
    await callback.answer()



#функция обработки кнопки к занятиям
@dp.callback_query(F.data == "go_to_lessons")
async def go_to_lessons(callback: types.CallbackQuery, state: FSMContext):
    video=FSInputFile("image/level_up.mp4")
    await callback.message.answer_video(video=video, caption ="<b> Твой учебный план на сегодня:</b>\n\nВыбери раздел, с которого хочешь начать. Рекомендую чередовать теорию и практику!",
                                     reply_markup=get_lessons_keyboard(), parse_mode="HTML")
    await callback.answer()


#Функция приглашения друзей
@dp.callback_query(F.data == "invite_friend")
async def process_invite_button(callback: types.CallbackQuery, state: FSMContext):
    link = await create_start_link(callback.bot, str(callback.from_user.id), encode=True)
    text = (f"<b>Пригласи друга и учитесь вместе!</b>\n\n"
            f"Твоя ссылка:\n <code>{link}</code>\n\n"
            f"Отправь её другу, и я сообщу тебе, когда он присоедениться!")
    await callback.message.answer(text, parse_mode="HTML")
    await callback.answer()


#показываем прогресс в личном кабинете

@dp.callback_query(F.data == "show_progress")
async def show_progress_page(callback: types.CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    read_list = get_read_stories(user_id)

    if not read_list:
        text = "Ты еще не прочитал ни одной истории. Самое время начать!"
    else:
        story_list = [f" {title}" for title in read_list]
        stories_str = "\n" .join(story_list)
        text = f"<b> Твой прогресс: </b>\n\n Прочитано историй: {len(read_list)}\n\n{stories_str}"

    builder = InlineKeyboardBuilder()
    builder.button(text="Читать ещё", callback_data="read_story")
    builder.button(text=" Назад", callback_data="my_profile")
    builder.adjust(1)
    completed = 0 # добавить получение количества пройденных уроков
    photo = FSInputFile(f"image/progress/{completed * 10}.jpg")
    await callback.message.answer_photo(
        photo=photo, caption = f"<b>Твой прогресс: </b>\n\n Прочитано историй: {len(read_list)}\n\n{stories_str}", reply_markup=builder.as_markup()
        )
    await callback.message.delete()
    await callback.answer()


#функция, которая создает кнопки

async def main():
    init_db()
    print("Бот запущен... 🌸")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == '__main__':
    asyncio.run(main())
