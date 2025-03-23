import logging
import asyncio
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from handlers import router

# Включаем логирование
logging.basicConfig(level=logging.INFO)

# Создаём бота и диспетчер
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Регистрируем обработчики
dp.include_router(router)

# Главная функция запуска бота
async def main():
    print("Бот запущен...")
    try:
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        print("Бот остановлен")
    finally:
        await bot.close()

# Запуск бота
if __name__ == "__main__":
    asyncio.run(main())
