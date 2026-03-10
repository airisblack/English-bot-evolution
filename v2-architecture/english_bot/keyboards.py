from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


#кнопки главного меню
def get_main_menu():
    # создаем список кнопок
    buttons = [
        [InlineKeyboardButton(text="📖 К занятиям", callback_data="get_my_mentor")],
        [InlineKeyboardButton(text = "Профиль 👤", callback_data="my_profile"),
         InlineKeyboardButton(text = "⚙️Настройки", callback_data="open_settings")],
    ]

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

    return keyboard
#кнопки выбора наставника
def get_mentor_menu():

    buttons = [[InlineKeyboardButton(text="Axel", callback_data="set_mentor_Axel")],
               [InlineKeyboardButton(text="Daphny", callback_data="set_mentor_Daphny")],
               [InlineKeyboardButton(text="Iris", callback_data="set_mentor_Iris")],
               [InlineKeyboardButton(text="Lucas and Elliot", callback_data="set_mentor_Lucas_and_Elliot")],]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

#кнопка возврата в меню
def get_back_to_menu():

    buttons = [[InlineKeyboardButton(text="⬅️ Вернуться в меню", callback_data="go_to_main")],]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


#кнопки профиля

def get_profile_menu():

    buttons = [[InlineKeyboardButton(text="👩🏻‍🏫 К занятиям!", callback_data="get_my_mentor")],
               [InlineKeyboardButton(text="📈Мой прогресс", callback_data="get_progress")],
               [InlineKeyboardButton(text= "📚Словарик", callback_data="get_dictionary")],
               [InlineKeyboardButton(text="👥Пригласить друга", callback_data="get_invite_friend")],
               [InlineKeyboardButton(text="⬅️ Вернуться в меню", callback_data="go_to_main")]]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

#кнопка возврата в профиль

def get_back_profile():

    buttons = [[InlineKeyboardButton(text="⬅️ Вернуться в профиль ", callback_data="my_profile")]]

    return InlineKeyboardMarkup(inline_keyboard=buttons)

#кнопки меню наставник
def get_mentor_profile():

    buttons = [[InlineKeyboardButton(text="Читать историю Наставника", callback_data="read_mentor_stories")],
               [InlineKeyboardButton(text="Чат с наставником", callback_data="chat_with_mentor")],
               [InlineKeyboardButton(text="⬅️ Вернуться в профиль ", callback_data="my_profile")]]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


#кнопки меню подтверждения выбора наставника

def get_mentor_chose():
    buttons = [ [InlineKeyboardButton(text="Подтвердить выбор", callback_data="mentor_chose")],
                [InlineKeyboardButton(text="Назад к выбору наставника", callback_data="get_back_to_mentor_menu")],]
    return InlineKeyboardMarkup(inline_keyboard=buttons)