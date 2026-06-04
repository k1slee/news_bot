import aiohttp
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
NEWS_API_URL = "https://newsapi.org/v2/everything"

async def fetch_news(query: str, days_back: int = 7, page_size: int = 5):
    if not NEWS_API_KEY:
        return [], "API ключ не найден. Проверьте файл .env"
    
    from_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
    to_date = datetime.now().strftime("%Y-%m-%d")

    params = {
        'q': query,
        'apiKey': NEWS_API_KEY,
        'language': "ru",
        'sortBy': "publishedAt",      
        'from': from_date,
        "to": to_date,
        "pageSize": page_size
    }

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(NEWS_API_URL, params=params, timeout=10) as resp:
                print(f"NewsAPI status: {resp.status}")
                if resp.status == 200:
                    data = await resp.json()
                    print("Ответ API:", data)
                    if data.get("status") == "ok":
                        articles = data.get("articles", [])
                        if not articles:
                            return [], "По вашему запросу нет новостей за последние 7 дней."
                        return articles, None
                    else:
                        error_msg = data.get("message", "Неизвестная ошибка API")
                        return [], f"API вернул ошибку: {error_msg}"
                elif resp.status == 401:
                    return [], "Ошибка авторизации API (неверный ключ). Сообщите разработчику."
                elif resp.status == 429:
                    return [], "Лимит запросов на сегодня исчерпан. Попробуйте завтра."
                else:
                    error_text = await resp.text()
                    print("Ошибка API:", resp.status, error_text)
                    return [], f"Ошибка API: статус {resp.status}"
        except aiohttp.ClientError as e:
            return [], f"Сетевая ошибка: {e}"
        except Exception as e:
            return [], f"Неожиданная ошибка: {e}"