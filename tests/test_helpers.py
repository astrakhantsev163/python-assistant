from datetime import datetime

import pytest
import requests

from config import RU_DAYS
from helpers.news import News
from helpers.weather import Weather
from utils.header_data import get_currency_values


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

    def get(self, url, timeout=None):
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


CBR_XML = (
    '<?xml version="1.0" encoding="windows-1251"?>'
    '<ValCurs Date="05.12.2026" name="Foreign Currency Market">'
    '<Valute ID="R01030"><NumCode>012</NumCode><CharCode>DZD</CharCode>'
    "<Nominal>100</Nominal><Name>Алжирский динар</Name><Value>60,1438</Value></Valute>"
    '<Valute ID="R01235"><NumCode>840</NumCode><CharCode>USD</CharCode>'
    "<Nominal>1</Nominal><Name>Доллар США</Name><Value>83,3782</Value></Valute>"
    '<Valute ID="R01239"><NumCode>978</NumCode><CharCode>EUR</CharCode>'
    "<Nominal>1</Nominal><Name>Евро</Name><Value>90,2736</Value></Valute>"
    "</ValCurs>"
).encode("windows-1251")


class XmlResponse:
    def __init__(self, content, status_code=200):
        self.content = content
        self.status_code = status_code


def test_news_returns_rates_per_unit():
    news = News(http_client=FakeHttp(response=XmlResponse(CBR_XML)))

    rates = news.get_currency_rates(["USD", "EUR", "DZD"])

    assert rates["USD"] == pytest.approx(83.3782)
    assert rates["EUR"] == pytest.approx(90.2736)
    assert rates["DZD"] == pytest.approx(0.601438)


def test_news_raises_on_network_error():
    news = News(
        http_client=FakeHttp(error=requests.exceptions.ConnectionError("нет сети"))
    )

    with pytest.raises(ValueError, match="не были получены"):
        news.get_currency_rates(["USD"])


def test_news_raises_when_currency_missing():
    news = News(http_client=FakeHttp(response=XmlResponse(CBR_XML)))

    with pytest.raises(ValueError, match="GBP"):
        news.get_currency_rates(["GBP"])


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


def test_weather_parses_current():
    payload = {
        "main": {"temp": -3.7, "feels_like": -8.2, "humidity": 80},
        "wind": {"speed": 4.26},
        "weather": [{"main": "Snow"}],
    }
    weather = Weather("Saint Petersburg", http_client=FakeHttp(FakeResponse(payload)))

    assert weather.get_current() == {
        "temperature": -3,
        "feels_like": -8,
        "humidity": 80,
        "wind_speed": 4.3,
        "weather_type": "Снег",
    }


def test_weather_parses_forecast_details():
    payload = {
        "list": [
            {
                "dt_txt": "2026-12-07 12:00:00",
                "main": {"temp": 1.9, "feels_like": -2.4, "humidity": 70},
                "wind": {"speed": 3.14},
                "weather": [{"main": "Rain"}],
            }
        ]
    }
    weather = Weather("Moscow", http_client=FakeHttp(FakeResponse(payload)))

    forecast = weather.get_forecast()

    assert forecast == [
        {
            "day_of_week": RU_DAYS[datetime(2026, 12, 7).weekday()],
            "time": datetime(2026, 12, 7, 12).time(),
            "temperature": 1,
            "feels_like": -2,
            "humidity": 70,
            "wind_speed": 3.1,
            "weather_type": "Дождь",
        }
    ]


def test_weather_current_unknown_type_fallback():
    payload = {
        "main": {"temp": 1, "feels_like": 1, "humidity": 50},
        "wind": {"speed": 1},
        "weather": [{"main": "UnknownType"}],
    }
    weather = Weather("Moscow", http_client=FakeHttp(FakeResponse(payload)))

    assert weather.get_current()["weather_type"] == "Неизвестно"


def test_weather_current_raises_on_bad_status():
    weather = Weather(
        "Moscow", http_client=FakeHttp(FakeResponse({}, status_code=401))
    )

    with pytest.raises(ValueError, match="401"):
        weather.get_current()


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

    assert get_currency_values(StubNews()) == (90.12, 100.0)


def test_currency_values_fallback_on_error():
    class BrokenNews:
        def get_currency_rates(self, currencies):
            raise RuntimeError("boom")

    assert get_currency_values(BrokenNews()) == ("Нет данных", "Нет данных")
