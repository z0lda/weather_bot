from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='Показать прогноз погоды.')],
        [KeyboardButton(text='Поменять отслеживаемый город.')]
    ],
    resize_keyboard=True
)