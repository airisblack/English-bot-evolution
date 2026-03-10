import os
from pyexpat.errors import messages
import re
from aiogram import Router, F, Bot
from aiogram.enums import ChatAction
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery, FSInputFile, InlineKeyboardMarkup, user
from aiogram.filters import Command
from pydantic.v1.validators import anystr_strip_whitespace
from typing import Union
import database as db
from keyboards import get_main_menu, get_mentor_menu, get_back_to_menu, get_profile_menu, get_back_profile, get_mentor_profile,get_mentor_chose # импортируем кнопки

router = Router()
#Классы
#класс регистрации
class Registration(StatesGroup):
    name = State()
    age = State()
    level = State()
    mentor = State()
#класс чатов
class ChatStates(StatesGroup):
    mentor_chat = State()


#общие функции чтобы не плодить много кода
#функция личного кабинета
async def show_profile_menu(event:Union[Message, CallbackQuery], state: FSMContext):
    video = FSInputFile("image_and_video/profile_bg.mp4")
    user_id = event.from_user.id
    user_data = db.get_user_info(user_id)

    if user:
        name = user_data[1]
        level = user_data[3]
        mentor = user_data[4]
        xp = user_data[5]

        caption=(f"Личный кабинет\n\n"f" Имя: {name}\n"f"Уровень: {level}\n"f"Ментор: {mentor}\n" f"XP: {xp}\n" f"К новым знаниям!")
        target = event if isinstance(event, Message) else event.message
        await target.answer_video(video=video, caption=caption,reply_markup=get_profile_menu())

#функция к занятиям
async def show_learning_menu(message:Message, user_id: int, state: FSMContext):

    mentor_name = db.user_mentor(user_id)

    print(f"DEBUG {mentor_name}")

    if mentor_name == "Axel":
        video = FSInputFile("image_and_video/Axel_greeting.mp4")

    elif mentor_name == "Iris":
        video = FSInputFile("image_and_video/Iris_greeting.mp4")

    elif mentor_name == "Daphny":
        video = FSInputFile("image_and_video/Daphny_greeting.mp4")

    elif mentor_name == "Lucas and Elliot":
        video = FSInputFile("image_and_video/Lucas_and_Elliot_greeting.mp4")

    else:
        video = FSInputFile("image_and_video/Daphny_greeting.mp4")
    await message.answer_video(video=video, caption="Чем с тобой займемся сегодня?",
                                        reply_markup=get_mentor_profile())



#функция настройки
async def show_setting_menu(message:Message, state: FSMContext):  # чистим переписку
    video = FSInputFile("image_and_video/tmaintence.mp4")
    await message.answer_video(video=video,
                                        caption="Раздел в разработке 🛠\n\n Здесь скоро будут настройки профиля. А пока возвращайся в меню!",
                                        reply_markup=get_back_to_menu())



#функция обработки команды страт
@router.message(Command('start'))
async def start_reg(message: Message, state: FSMContext):
    args = message.text.split()
    referrer_id = None
    if len(args) > 1 and args[1].isdigit():
        referrend_by= int(args[1])
        await state.update_data(referrend_by=referrend_by)
        if referrend_by == message.from_user.id:
            referrend_by = None
    user_id = message.from_user.id
    if db.user_exists(user_id):
        video = FSInputFile("image_and_video/level_up.mp4")
        await message.answer_video(video=video, caption="C возращением!",
                                            reply_markup=get_main_menu())

    else:
        photo = FSInputFile("image_and_video/start_photo.jpg")
        await message.answer_photo(photo = photo, caption = "Welcome to Neon Academy! Давай зарегестрируемся! Как тебя зовут?")
        await state.set_state(Registration.name)

@router.message(Registration.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Сколько тебе лет?")
    await state.set_state(Registration.age)

@router.message(Registration.age)
async def get_age(message: Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("Пожалуйста, введите возраст цифрами.")
    await state.update_data(age=int(message.text))
    from keyboards import get_main_menu
    await message.answer("Понял! Теперь выбери своего наставника: ", reply_markup=get_mentor_menu())
    await state.set_state(Registration.mentor)

@router.callback_query(Registration.mentor, F.data.startswith("set_mentor_"))
async def set_mentor(callback: CallbackQuery, state: FSMContext):
    mentor = callback.data.replace("set_mentor_", "")
    await state.update_data(selected_mentor=mentor)
    video = FSInputFile(f"image_and_video/{mentor}_greeting.mp4")

    await callback.message.answer_video(video=video, caption="Подтверждаешь Выбор?",
                                        reply_markup=get_mentor_chose())
    await callback.answer()

#Обработка кнопки обратно к выбору ментора
@router.callback_query(F.data == "get_back_to_mentor_menu")
async def mentors(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Registration.mentor)
    await callback.message.delete()
    await callback.message.answer(text="Выбери наставника: ", reply_markup=get_mentor_menu())
    await callback.answer()


@router.callback_query(Registration.mentor, F.data.startswith("mentor_chose"))
async def confirm_registration(callback: CallbackQuery, state: FSMContext):

    data = await state.get_data()
    mentor = data.get("selected_mentor")
    video = FSInputFile("image_and_video/level_up.mp4")
    #сохраняем в базу уровень пока прописываем
    db.add_user(user_id=callback.from_user.id, name= data["name"], age = data["age"], level = "Beginner", mentor = mentor, referrend_by=data.get("referrend_by") )

    await callback.message.edit_caption( aption=f"Регистрация завершена! Твой наставник {mentor}")
    await callback.message.answer_video(video=video, caption = "Добро пожаловать в обучение! Выбери раздел: ", reply_markup=get_main_menu())
    await state.clear()
    await callback.answer()


#обработчики команд(не путать с кнопками) кнопки в отдельном блоке
#обработка команды профиль
@router.message(Command("profile"))
async def profile_command(message: Message, state: FSMContext):
    await show_profile_menu(message,state)
#обработка команды настройки
@router.message(Command("settings"))
async def settings_command(message: Message, state: FSMContext):
    await show_setting_menu(message,state)

#обработка команды к занятиям
@router.message(Command("learning"))
async def learning_command(message: Message, state: FSMContext):
    await show_learning_menu(message,message.from_user.id, state)

#обработчики кнопок функций!!!!! не путать с командами
#обработка кнопки мой профиль
@router.callback_query(F.data == "my_profile")
async def my_profile(callback: CallbackQuery, state:FSMContext):
    await callback.message.delete()
    await show_profile_menu(callback,state)
    await callback.answer()


#обработка кнопки настройки
@router.callback_query(F.data == "open_settings")
async def open_settings(callback: CallbackQuery, state: FSMContext):
    await callback.message.delete()
    await show_setting_menu(callback.message,state)
    await callback.answer()




#обработка кнопки назад в меню
@router.callback_query(F.data == "go_to_main")
async def go_to_main(callback: CallbackQuery):
    await callback.message.delete()
    video = FSInputFile("image_and_video/level_up.mp4")
    await callback.message.answer_video(video=video, caption="Главное Меню", reply_markup=get_main_menu())
    await callback.answer()


#Обработка кнопок профиля (к занятиям, прогресс, пригласи друга, словарик
#обработка кнопки мой прогресс
@router.callback_query(F.data == "get_progress")
async  def user_progress(callback: CallbackQuery,state: FSMContext ):
    await callback.message.delete()
    video = FSInputFile("image_and_video/tmaintence.mp4")
    await callback.message.answer_video(video=video, caption = "Ведутся работы! Скоро все наладим", reply_markup=get_back_profile())
    await callback.answer()

#обработка кнопки к занятиям
@router.callback_query(F.data == "get_my_mentor")
async def show_my_mentor(callback: CallbackQuery, state: FSMContext):
    await callback.message.delete()
    await show_learning_menu(callback.message,callback.from_user.id, state)
    await callback.answer()




#обработка кнопки словарик
@router.callback_query(F.data == "get_dictionary")
async def show_dictionary(callback: CallbackQuery):
    await callback.message.delete()
    video = FSInputFile("image_and_video/tmaintence.mp4")
    await callback.message.answer_video(video=video, caption="Ведутся работы! Скоро все наладим",
                                        reply_markup=get_back_profile())
    await callback.answer()


#обработка кнопки пригласить друга
@router.callback_query(F.data == "get_invite_friend")
async def show_invite_friend(callback: CallbackQuery):
    await callback.message.delete()
    bot_info = await callback.bot.get_me()
    bot_username = bot_info.username
    invite_link  = f"https://t.me/{bot_username}?start={callback.from_user.id}"

    photo = FSInputFile("image_and_video/invite.jpg")
    await callback.message.answer_photo(photo=photo, caption=f"Твоя реферальная ссылка: \n\n {invite_link}\n\n Скопируй её и отправь другу",
                                        reply_markup=get_back_profile())
    await callback.answer()


#обработка кнопок меню к занятиям
#кнопка читать историю от ментора
@router.callback_query(F.data == "read_mentor_stories")
async def show_mentor_stories(callback: CallbackQuery):
    await callback.message.delete()
    video = FSInputFile("image_and_video/tmaintence.mp4")
    await callback.message.answer_video(video=video, caption="Ведутся работы! Скоро все наладим",
                                        reply_markup=get_back_profile())
    await callback.answer()

#Чат с наставником
@router.callback_query(F.data == "chat_with_mentor")
async def start_chat_with_mentor(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ChatStates.mentor_chat)
    await callback.message.answer("Welcome to the English-only zone!\n" "Пиши только на английском!\n""Чтобы выйти, напиши /stop")

    await callback.answer()

#чат с наставником
@router.message(ChatStates.mentor_chat)
async def mentor_chat(message: Message, state: FSMContext):
    if message.text == "/stop":
        await state.clear()
        return await message.answer("Вы вышли из чата. Возвращайтесь скорее!")
    if bool(re.search('[а-яА-я]', message.text)):
        await message.reply("Don't speak Russion here!❌\n""Try to express your thought in English. I'm waiting!")
    else:
        await message.answer("Great! you are doin well. +1 XP 🌟")
        db.add_xp(message.from_user.id, 1)