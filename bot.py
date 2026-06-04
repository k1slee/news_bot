import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv
import os

from news_api import fetch_news

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

bot = Bot(token = TELEGRAM_TOKEN)
dp = Dispatcher()

logging.basicConfig(level=logging.INFO)

def format_news_list(articles, query):
    if not articles:
        return "Not news"
    header = f"<b>Новости по запросу {query} за последние 7 дней:</b>\n\n"
    body = ""
    for i, art in enumerate(articles, 1):
        tittle = art.get("tittle", "Без заголовка")
        url = art.get("url", "#")
        description = art.get("description", "")

        if description and len(description) > 200:
            description = description[:200] + "..."

        body += (
            f"{i}. <b>{tittle}</b>\n"
            f"{description}\n"
            f"<a href = '{url}'> Читать далее</a>\n\n"
        )

        if len(header + body) > 3900:
            body +="... Показана не вся новость"
            break
    return header + body


@dp.message(Command("start"))
async def start_command(message: types.Message):
    await message.answer(
        "Привет, я новостной бот\n"
        "Отправь команду /news (тема) и я пришлю тебе новости на эту тему \n"
        "Пример /news искуственный интеллект"
    )


@dp.message(Command("news"))
async def news_command(message: types.Message):
    query = message.text.replace("/news", "").strip()
    if not query:
        await message.answer(
            "Укажите тему поиска\n"
        )
        return
    
    await bot.send_chat_action(message.chat.id, action= "typing")
    articles, error = await fetch_news(query, days_back = 7, page_size = 5)

    if error:
        await message.answer(f" {error}")
        return
    
    if not articles:
        await message.answer(f" По запросу {query} ничего не найдено")
        return

    answer = format_news_list(articles, query)

    await message.answer(answer, parse_mode="HTML", disable_web_page_preview = False)

async def main():
    logging.info("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
