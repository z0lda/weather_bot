import logging
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web
from config import BOT_TOKEN, WEBHOOK_HOST
import os

WEBHOOK_PATH = "/webhook"
WEBHOOK_URL = f"{WEBHOOK_HOST}{WEBHOOK_PATH}"
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# === Обработчики ===
@dp.message()
async def handle_message(message: Message):
    await message.answer("Привет! Я работаю через Webhook (aiogram 3.x)")

# === Запуск приложения ===
async def on_startup(app: web.Application):
    await bot.set_webhook(WEBHOOK_URL)
    print("Webhook установлен.")

async def on_shutdown(app: web.Application):
    await bot.delete_webhook()
    print("Webhook удалён.")

def main():
    app = web.Application()
    app.on_startup.append(on_startup)
    app.on_shutdown.append(on_shutdown)

    SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path=WEBHOOK_PATH)

    setup_application(app, dp, bot=bot)

    port = int(os.getenv('PORT', 8080))  # Render передает PORT через переменную окружения
    web.run_app(app, host='0.0.0.0', port=port)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    main()