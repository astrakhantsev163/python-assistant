from datetime import datetime

import pytest
import requests

import main
from config import RU_DAYS
from helpers.news import News
from helpers.weather import Weather


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code
        self.text = ""

    def json(self):
        return self.payload


class FakeHttp:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error

    def get(self, url):
        if self.error is not None:
            raise self.error
        if callable(self.response):
            return self.response(url)
        return self.response


@pytest.fixture(autouse=True)
def clear_weather_cache():
    Weather.get_weather_for_21_hours.cache_clear()
    yield
    Weather.get_weather_for_21_hours.cache_clear()


def test_news_returns_rates():
    def fake_get(url):
        currency = url.rsplit("/", 1)[-1]
        rate = 90.0 if currency == "USD" else 100.0
        return FakeResponse({"result": "success", "conversion_rates": {"RUB": rate}})

    news = News(http_client=FakeHttp(response=fake_get))

    assert news.get_currency_rates(["USD", "EUR"]) == {"USD": 90.0, "EUR": 100.0}


def test_news_returns_error_message():
    news = News(
        http_client=FakeHttp(error=requests.exceptions.ConnectionError("нет сети"))
    )

    result = news.get_currency_rates(["USD"])

    assert "Данные о курсе валют не были получены" in result


def test_weather_parses_forecast():
    payload = {
        "list": [
            {
                "dt_txt": "2026-12-07 12:00:00",
                "main": {"temp": 1.9},
                "weather": [{"main": "Clear"}],
            },
            {
                "dt_txt": "2026-12-07 15:00:00",
                "main": {"temp": 2.1},
                "weather": [{"main": "UnknownType"}],
            },
        ]
    }
    weather = Weather("Moscow", http_client=FakeHttp(FakeResponse(payload)))

    days, times, temperatures, weather_types = weather.get_weather_for_21_hours()

    expected_day = RU_DAYS[datetime(2026, 12, 7).weekday()]
    assert days == [expected_day, expected_day]
    assert [time.hour for time in times] == [12, 15]
    assert temperatures == [1, 2]
    assert weather_types == ["Ясно", "Неизвестно"]


def test_weather_raises_on_bad_status():
    weather = Weather(
        "Moscow", http_client=FakeHttp(FakeResponse({}, status_code=500))
    )

    with pytest.raises(ValueError, match="500"):
        weather.get_weather_for_21_hours()


def test_currency_values_round_rates():
    class StubNews:
        def get_currency_rates(self, currencies):
            return {"USD": "90.123", "EUR": 100}

    assert main.get_currency_values(StubNews()) == (90.12, 100.0)


def test_currency_values_fallback_on_error():
    class BrokenNews:
        def get_currency_rates(self, currencies):
            raise RuntimeError("boom")

    assert main.get_currency_values(BrokenNews()) == ("Нет данных", "Нет данных")
