import os
import threading
from datetime import time

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("BOT_TOKEN", "123456:TEST_TOKEN")

import main  # noqa: E402
from db.postgres import Base  # noqa: E402
from utils.telegram_auth import SESSION_COOKIE, TelegramAuth  # noqa: E402

TEST_BOT_TOKEN = "123456:TEST_TOKEN"
TEST_USER_ID = 111


class FakeBot:
    def __init__(self):
        self.started = threading.Event()
        self.stopped = threading.Event()
        self.sent_messages = []
        self.handlers = []

    def run_bot(self):
        self.started.set()

    def stop_bot(self):
        self.stopped.set()

    def message_handler(self, *args, **kwargs):
        """Регистрирует хэндлер и возвращает его без изменений."""

        def register(func):
            self.handlers.append((kwargs.get("func"), func))
            return func

        return register

    def send_message(self, chat_id, text, reply_markup=None):
        self.sent_messages.append(text)


class FakeWeather:
    def __init__(self, city):
        self.city = city

    def get_current(self):
        return {
            "temperature": 1,
            "feels_like": 0,
            "humidity": 70,
            "wind_speed": 3.0,
            "weather_type": "Ясно",
        }

    def get_forecast(self):
        return [
            {
                "day_of_week": "Понедельник",
                "time": time(12, 0),
                "temperature": 2,
                "feels_like": -1,
                "humidity": 65,
                "wind_speed": 4.5,
                "weather_type": "Облачно",
            }
        ]

    def get_weather_for_21_hours(self):
        return ["Понедельник"], [time(12, 0)], [1], ["Ясно"]


class FakeNews:
    def get_currency_rates(self, currencies):
        return dict.fromkeys(currencies, 90.0)


@pytest.fixture()
def db_engine():
    """SQLite-движок в памяти с созданными таблицами."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def session(db_engine) -> Session:
    """Сессия к тестовой БД."""
    factory = sessionmaker(bind=db_engine, autocommit=False, autoflush=False)
    db = factory()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def fake_bot():
    return FakeBot()


@pytest.fixture()
def telegram_auth() -> TelegramAuth:
    """Проверка Telegram с тестовым токеном и одним разрешённым пользователем."""
    return TelegramAuth(bot_token=TEST_BOT_TOKEN, allowed_ids=frozenset({TEST_USER_ID}))


@pytest.fixture()
def app(db_engine, fake_bot, telegram_auth):
    """Приложение с тестовой БД и заглушками внешних сервисов."""
    return main.create_app(
        bot=fake_bot,
        db_engine=db_engine,
        weather_factory=FakeWeather,
        news_factory=FakeNews,
        telegram_auth=telegram_auth,
    )


@pytest.fixture()
def client(app, telegram_auth) -> TestClient:
    """Клиент с сессией разрешённого пользователя."""
    test_client = TestClient(app)
    test_client.cookies.set(SESSION_COOKIE, telegram_auth.issue_session(TEST_USER_ID))
    try:
        yield test_client
    finally:
        test_client.close()


@pytest.fixture()
def anonymous_client(app) -> TestClient:
    """Клиент без сессии Telegram."""
    test_client = TestClient(app)
    try:
        yield test_client
    finally:
        test_client.close()
