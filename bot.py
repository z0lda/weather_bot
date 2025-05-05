import logging
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from handlers import router

# Включаем логирование
logging.basicConfig(level=logging.INFO)

# Создаём бота, диспетчер, хранилище данных
storage = MemoryStorage()
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=storage)

# Регистрируем обработчики
dp.include_router(router)

# Главная функция запуска бота
async def main():
    print("Бот запущен...")
    async with bot:
        await dp.start_polling(bot)

# Запуск бота
if __name__ == "__main__":
    asyncio.run(main())
