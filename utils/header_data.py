from collections.abc import Callable

from config import City, logger
from helpers.news import News
from helpers.weather import Weather


def get_currency_values(news: News) -> tuple[float | str, float | str]:
    """Возвращает курсы USD/EUR или «Нет данных», если сервис недоступен."""
    try:
        rates = news.get_currency_rates(["USD", "EUR"])
        return round(float(rates["USD"]), 2), round(float(rates["EUR"]), 2)
    except Exception as e:
        logger.error(f"Ошибка при получении валют. Причина: {e}")
        return "Нет данных", "Нет данных"


def get_weather_values(
    city_en: str, weather_factory: Callable[[str], Weather]
) -> tuple[dict | None, list[dict]]:
    """Возвращает текущую погоду и прогноз или (None, []), если сервис недоступен."""
    try:
        weather = weather_factory(city_en)
        return weather.get_current(), weather.get_forecast()
    except Exception as e:
        logger.error(f"Ошибка при получении погоды. Причина: {e}")
        return None, []


def build_header_data(
    city_en: str, news: News, weather_factory: Callable[[str], Weather]
) -> dict:
    """Собирает данные шапки и попапа: погода, прогноз, курсы USD/EUR и список городов.

    :param city_en: английское название выбранного города.
    :param news: сервис курсов валют.
    :param weather_factory: фабрика Weather по названию города.
    :return: словарь city, city_en, cities, weather (dict или None), forecast, usd, eur.
    """
    usd, eur = get_currency_values(news)
    weather, forecast = get_weather_values(city_en, weather_factory)
    return {
        "city": City.get_ru_name_by_en(city_en),
        "city_en": city_en,
        "cities": [(city.en_name, city.ru_name) for city in City],
        "weather": weather,
        "forecast": forecast,
        "usd": usd,
        "eur": eur,
    }
