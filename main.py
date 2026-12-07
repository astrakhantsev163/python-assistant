from collections.abc import Callable
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Thread

import uvicorn
from fastapi import APIRouter, Depends, FastAPI, Request
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session
from starlette.staticfiles import StaticFiles

from config import logger, parse_user_ids, settings
from db.cruds import crud_purchases
from db.models import models_doctors, models_purchases
from db.postgres import create_session_factory, engine
from dependencies import (
    NotAuthorizedError,
    get_db,
    get_header_data,
    require_telegram_user,
)
from helpers.news import News
from helpers.weather import Weather
from routers import auth, doctors, purchase
from telegram_bot.telegram_bot import TelegramBot
from utils.decorators import render_main_template, templates
from utils.telegram_auth import TelegramAuth
from utils.ttl_cache import TTLCache

HEADER_CACHE_TTL_SECONDS = 300

styles = Path(__file__).parent / "static"
router = APIRouter()


@router.get("/health")
async def health():
    """Проверка доступности приложения."""
    return {"status": "ok"}


@router.get("/", dependencies=[Depends(require_telegram_user)])
@render_main_template("index.html")
async def get_main_page(
    request: Request,
    db: Session = Depends(get_db),
    header: dict = Depends(get_header_data),
):
    """Главная: позиции закупки, которых на исходе; погода и курсы — в шапке."""
    return {"low_items": crud_purchases.get_low_items(db)}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Готовит таблицы и запускает/останавливает Telegram-бота."""
    models_doctors.Base.metadata.create_all(bind=app.state.db_engine)
    models_purchases.Base.metadata.create_all(bind=app.state.db_engine)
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
    telegram_auth: TelegramAuth | None = None,
) -> FastAPI:
    """Собирает приложение; зависимости можно заменить в тестах.

    :param bot: Telegram-бот или None — тогда создаётся по BOT_TOKEN.
    :param db_engine: движок SQLAlchemy; по умолчанию из настроек.
    :param weather_factory: фабрика Weather по названию города.
    :param news_factory: фабрика сервиса курсов валют.
    :param telegram_auth: проверка Telegram-пользователей; по умолчанию из настроек.
    :return: готовое приложение FastAPI.
    """
    app = FastAPI(lifespan=lifespan)
    app.state.telegram_bot = bot
    app.state.db_engine = db_engine if db_engine is not None else engine
    app.state.session_factory = create_session_factory(app.state.db_engine)
    app.state.weather_factory = weather_factory
    app.state.news_factory = news_factory
    app.state.header_cache = TTLCache(ttl_seconds=HEADER_CACHE_TTL_SECONDS)
    app.state.telegram_auth = telegram_auth or TelegramAuth(
        bot_token=settings.BOT_TOKEN or "",
        allowed_ids=parse_user_ids(settings.TG_ALLOWED_IDS),
    )

    @app.exception_handler(NotAuthorizedError)
    async def access_denied(request: Request, exc: NotAuthorizedError):
        """Страница «доступ закрыт»: открывает Mini App и подтверждает вход через Telegram."""
        return templates.TemplateResponse(
            request, "access_denied.html", status_code=403
        )

    app.mount("/static", StaticFiles(directory=styles.resolve()), name="static")
    app.include_router(router)
    app.include_router(auth.router)
    app.include_router(doctors.router)
    app.include_router(purchase.router)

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
    uvicorn.run("main:app", host="0.0.0.0", port=8010, log_level="debug", reload=True)
