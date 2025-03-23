from aiogram import types, Router
from aiogram.filters import Command
from weather import get_weather

# Создаём роутер для регистрации обработчиков
router = Router()

# Обработчик команды /start
@router.message(Command("start"))
async def start_command(message: types.Message):
    await message.answer("Привет! Введи название города, и я отправлю прогноз погоды.")

# Обработчик сообщений с названием города
@router.message()
async def weather_command(message: types.Message):
    city = message.text
    weather_info = get_weather(city)
    await message.answer(weather_info)
