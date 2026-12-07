from collections.abc import Callable
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Thread

import uvicorn
from fastapi import APIRouter, Depends, FastAPI, Request
from sqlalchemy.engine import Engine
from starlette.staticfiles import StaticFiles

from config import City, logger, settings
from db.models import models_doctors
from db.postgres import create_session_factory, engine
from dependencies import get_news, get_weather_factory
from helpers.news import News
from helpers.weather import Weather
from routers import doctors
from telegram_bot.telegram_bot import TelegramBot
from utils.decorators import render_main_template

styles = Path(__file__).parent / "static"
router = APIRouter()


def get_currency_values(news: News) -> tuple[float | str, float | str]:
    """Возвращает курсы USD/EUR или «Нет данных», если сервис недоступен."""
    try:
        rates = news.get_currency_rates(["USD", "EUR"])
        return round(float(rates["USD"]), 2), round(float(rates["EUR"]), 2)
    except Exception as e:
        logger.error(f"Ошибка при получении валют. Причина: {e}")
        return "Нет данных", "Нет данных"


@router.get("/health")
async def health():
    """Проверка доступности приложения."""
    return {"status": "ok"}


@router.get("/")
@render_main_template("index.html")
async def get_main_page(
    request: Request,
    city_choices: str = settings.DEFAULT_CITY,
    news: News = Depends(get_news),
    weather_factory: Callable[[str], Weather] = Depends(get_weather_factory),
):
    """Главная страница: курсы валют и прогноз для города по умолчанию."""
    usd, eur = get_currency_values(news)
    try:
        selected_city = next(city for city in City if city.ru_name == city_choices)
        weather = weather_factory(selected_city.en_name)
        day_of_week, time, temperature, weather_type = weather.get_weather_for_21_hours()
        weather_data = list(zip(day_of_week, time, temperature, weather_type))

        return {
            "weather_data": weather_data,
            "selected_city": selected_city.ru_name,
            "usd": usd,
            "eur": eur,
        }
    except Exception as e:
        logger.error(f"{e}")
        return {
            "weather_data": [],
            "selected_city": city_choices,
            "usd": usd,
            "eur": eur,
        }


@router.get("/weather")
@render_main_template("index.html")
async def get_weather_21_hours(
    request: Request,
    city: str,
    news: News = Depends(get_news),
    weather_factory: Callable[[str], Weather] = Depends(get_weather_factory),
):
    """Страница с прогнозом для выбранного города."""
    usd, eur = get_currency_values(news)
    city_en = City.get_en_name_by_ru(city)
    try:
        weather = weather_factory(city_en)
        day_of_week, time, temperature, weather_type = weather.get_weather_for_21_hours()
        weather_data = list(zip(day_of_week, time, temperature, weather_type))

        return {
            "weather_data": weather_data,
            "selected_city": city,
            "usd": usd,
            "eur": eur,
            "cookies": {"selected_city": city_en} if city_en else {},
        }
    except Exception as e:
        logger.error(f"{e}")
        return {
            "weather_data": [],
            "selected_city": city,
            "usd": usd,
            "eur": eur,
            "cookies": {"selected_city": city_en} if city_en else {},
        }


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Готовит таблицы и запускает/останавливает Telegram-бота."""
    models_doctors.Base.metadata.create_all(bind=app.state.db_engine)
    bot = app.state.telegram_bot or TelegramBot()
    app.state.telegram_bot = bot
    bot_thread = Thread(target=bot.run_bot, daemon=True)
    bot_thread.start()
    logger.info("Приложение запущено")
    yield
    bot.stop_bot()
    logger.info("Телеграм бот завершил работу")


def create_app(
    *,
    bot: TelegramBot | None = None,
    db_engine: Engine | None = None,
    weather_factory: Callable[[str], Weather] = Weather,
    news_factory: Callable[[], News] = News,
) -> FastAPI:
    """Собирает приложение; зависимости можно заменить в тестах.

    :param bot: Telegram-бот или None — тогда создаётся по BOT_TOKEN.
    :param db_engine: движок SQLAlchemy; по умолчанию из настроек.
    :param weather_factory: фабрика Weather по названию города.
    :param news_factory: фабрика сервиса курсов валют.
    :return: готовое приложение FastAPI.
    """
    app = FastAPI(lifespan=lifespan)
    app.state.telegram_bot = bot
    app.state.db_engine = db_engine if db_engine is not None else engine
    app.state.session_factory = create_session_factory(app.state.db_engine)
    app.state.weather_factory = weather_factory
    app.state.news_factory = news_factory

    app.mount("/static", StaticFiles(directory=styles.resolve()), name="static")
    app.include_router(router)
    app.include_router(doctors.router)

    # Middleware для отключения кэширования
    @app.middleware("http")
    async def add_no_cache_headers(request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = (
            "no-store, no-cache, must-revalidate, max-age=0"
        )
        return response

    return app


app = create_app()


# Запуск приложения
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, log_level="debug", reload=True)
