from aiogram import types, Router, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext

from clothing_advisor import ClothingAdvisor
from weather import get_weather
from states import UserCity

import keyboard as kb

# Создаём роутер для регистрации обработчиков
router = Router()

# Создаём "советчика"
advisor = ClothingAdvisor()

# Обработчик команды /start
@router.message(CommandStart())
async def start_command_register(message: types.Message, state: FSMContext):
    await state.set_state(UserCity.city)
    await message.answer("Привет! Я бот прогноза погоды и твой помощник в выборе подходящей одежды."
                         "\nПожалуйста, напиши город, который будешь отслеживать 🙃")

# Пользователь отправил название города
@router.message(UserCity.city)
async def set_city(message: types.Message, state: FSMContext):
    city = message.text.strip()
    if get_weather(city) == "Город не найден.":
        await message.answer("Город не найден 🥲\nПопробуйте написать его снова.")
        return

    await state.update_data(city=city)
    await state.set_state(None)
    await message.answer("Город успешно отслеживается!🥳\nВыбери в меню необходимый тебе пункт.",
                         reply_markup=kb.main)

@router.message(F.text == "Поменять отслеживаемый город.")
async def change_city(message: types.Message, state: FSMContext):
    await state.set_state(UserCity.city)
    await message.answer("Пожалуйста, напиши город, который будешь отслеживать 🙃")

# Логика обработки погоды
@router.message(F.text == "Показать прогноз погоды.")
async def weather_command(message: types.Message, state: FSMContext):
    data = await state.get_data()
    city = data.get("city")
    if not city:
        await message.answer("Не можем найти ваш город!😳"
              "\nВоспользуйся командой 'Поменять отслеживаемый город' в меню"
                             " или /start, если хочешь перезапустить меня!")

        return
    weather_info = get_weather(city)

    if "error" in weather_info:
        await message.reply(weather_info["error"])
    else:
        forecast_text = weather_info["readable_text"]
        recommendation_input = weather_info["recommendation_input"]

        clothing_recommendations_text = advisor.get_recommendation(
            temp_feels_like=recommendation_input["temp_feels_like"],
            weather_id=recommendation_input["weather_id"],
            wind_speed=recommendation_input["wind_speed"],
            humidity=recommendation_input["humidity"]
        )

        full_response = forecast_text + "\n" + clothing_recommendations_text
        await message.reply(full_response, parse_mode="Markdown")

@router.message()
async def non_command_handler(message: types.Message):
    await message.reply("Не уверен, что знаю такую команду☹️"
                        "\nВоспользуйся меню или /start, если хочешь перезапустить меня!")