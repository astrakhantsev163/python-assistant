from collections.abc import Callable, Iterator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from config import City
from helpers.news import News
from helpers.weather import Weather
from utils.header_data import build_header_data
from utils.telegram_auth import SESSION_COOKIE, TelegramAuth
from utils.ttl_cache import TTLCache

DEFAULT_CITY_EN = City.saint_petersburg.en_name


class NotAuthorizedError(Exception):
    """Запрос без действующей сессии Telegram."""


def get_telegram_auth(request: Request) -> TelegramAuth:
    """Проверка Telegram-пользователей из app.state."""
    return request.app.state.telegram_auth


def require_telegram_user(
    request: Request,
    auth: TelegramAuth = Depends(get_telegram_auth),
) -> int:
    """Возвращает user id из cookie сессии; без неё — NotAuthorizedError."""
    user_id = auth.user_id_from_session(request.cookies.get(SESSION_COOKIE))
    if user_id is None:
        raise NotAuthorizedError()
    return user_id


def get_db(request: Request) -> Iterator[Session]:
    """Сессия БД на время запроса."""
    db = request.app.state.session_factory()
    try:
        yield db
    finally:
        db.close()


def get_news(request: Request) -> News:
    """Сервис курсов валют."""
    return request.app.state.news_factory()


def get_weather_factory(request: Request) -> Callable[[str], Weather]:
    """Фабрика Weather для выбранного города."""
    return request.app.state.weather_factory


def get_header_data(
    request: Request,
    news: News = Depends(get_news),
    weather_factory: Callable[[str], Weather] = Depends(get_weather_factory),
) -> dict:
    """Данные шапки для города из cookie `selected_city`; по умолчанию Санкт-Петербург."""
    city_en = request.cookies.get("selected_city", DEFAULT_CITY_EN)
    if City.get_ru_name_by_en(city_en) is None:
        city_en = DEFAULT_CITY_EN
    cache: TTLCache = request.app.state.header_cache
    return cache.get_or_set(
        city_en,
        lambda: build_header_data(city_en, news, weather_factory),
        should_cache=lambda data: data["weather"] is not None,
    )
