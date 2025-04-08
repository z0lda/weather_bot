from aiogram import types, Router, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext

from weather import get_weather
from states import UserCity

import keyboard as kb

user_data = {}

# Создаём роутер для регистрации обработчиков
router = Router()


# Обработчик команды /start
@router.message(CommandStart())
async def start_command_register(message: types.Message, state: FSMContext):
    await state.set_state(UserCity.city)
    await message.answer("Привет! Я бот прогноза погоды и твой помощник в выборе подходящей одежды."
                         "\nПожалуйста, напиши город, который будешь отслеживать 🙃")

@router.message(UserCity.city)
async def set_city(message: types.Message, state: FSMContext):
    global user_data
    city = message.text
    if get_weather(city) == "Город не найден.":
        await message.answer("Город не найден 🥲\nПопробуйте написать его снова.")
        return

    await state.update_data(city=message.text)
    user_data = await state.get_data()
    await state.clear()
    await message.answer("Город успешно отслеживается!🥳\nВыбери в меню необходимый тебе пункт.",
                         reply_markup=kb.main)

@router.message(F.text == "Поменять отслеживаемый город.")
async def change_city(message: types.Message, state: FSMContext):
    await state.set_state(UserCity.city)
    await message.answer("Пожалуйста, напиши город, который будешь отслеживать 🙃")

# Обработчик сообщений с названием города
@router.message(F.text == "Показать прогноз погоды.")
async def weather_command(message: types.Message, state: FSMContext):
    global user_data
    city = user_data.get("city")
    if not city:
        await message.answer("Не можем найти ваш город!😳"
              "\nВоспользуйся командой 'Поменять отслеживаемый город' в меню"
                             " или /start, если хочешь перезапустить меня!")

        return
    weather_info = get_weather(user_data.get("city"))
    await message.answer(weather_info)

@router.message()
async def non_command_handler(message: types.Message):
    await message.reply("Не уверен, что знаю такую команду☹️"
                        "\nВоспользуйся меню или /start, если хочешь перезапустить меня!")