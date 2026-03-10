import  asyncio
import logging

from aiogram import Dispatcher, Bot
from aiogram.types import CallbackQuery, BotCommand

from config import TOKEN
from handlers import router
from database import init_db

async def main():
    init_db() #база данных
    #настройки бота
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    #подключаем обработчики (handlers)
    dp.include_router(router)

    print("Бот запущен и готов к работе!")
    await set_main_menu(bot)
    #запускаем бесконечный цикл
    await dp.start_polling(bot)


#функция меню в строке с вводом в телеграм
async def set_main_menu(bot: Bot):
    main_menu_comands = [BotCommand(command='/start', description="Регистрация и Главное меню"),
                         BotCommand(command="/learning", description="К занятиям"),
                         BotCommand(command="/profile", description="Мой профиль"),
                         BotCommand(command="/settings", description="Настройки")]

    await bot.set_my_commands(main_menu_comands)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO) #чтобы видеть ошибки в консоли
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот выключен")