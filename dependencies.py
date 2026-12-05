from collections.abc import Callable, Iterator

from fastapi import Request
from sqlalchemy.orm import Session

from helpers.news import News
from helpers.weather import Weather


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
