import logging
from datetime import datetime
from functools import lru_cache

import requests

from config import RU_DAYS, Translations, settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

REQUEST_TIMEOUT_SECONDS = 10


class Weather:
    """Погода OpenWeatherMap: текущая и прогноз на 7 точек по 3 часа (21 час)."""

    def __init__(self, city, http_client=requests):
        self.city = city
        self.http = http_client
        self.forecast_url = (
            f"{settings.FORECAST_URL}?q={city}&appid={settings.API_KEY}&units=metric"
        )
        self.current_url = (
            f"{settings.CURRENT_URL}?q={city}&appid={settings.API_KEY}&units=metric"
        )

    def get_current(self) -> dict:
        """Текущая погода в городе.

        :return: словарь temperature, feels_like, humidity, wind_speed, weather_type.
        :raises ValueError: если API ответил не 200.
        """
        return self._parse_point(self._get_json(self.current_url))

    def get_forecast(self) -> list[dict]:
        """Подробный прогноз на 7 точек (21 час).

        :return: список словарей day_of_week, time и поля из get_current().
        :raises ValueError: если API ответил не 200.
        """
        data = self._get_json(f"{self.forecast_url}&cnt=7")
        forecast = []
        for item in data["list"][:7]:
            date = datetime.strptime(item["dt_txt"], "%Y-%m-%d %H:%M:%S")
            forecast.append(
                {
                    "day_of_week": RU_DAYS[date.weekday()],
                    "time": date.time(),
                    **self._parse_point(item),
                }
            )
        return forecast

    @lru_cache(maxsize=10)
    def get_weather_for_21_hours(self) -> tuple:
        """Возвращает день недели, время, температуру и тип погоды по точкам.

        :return: кортеж из четырёх списков.
        """
        response = self.http.get(f"{self.forecast_url}&cnt=7")
        data = response.json()
        weather = {"day_of_week": [], "time": [], "temperature": [], "weather_type": []}
        day_of_week_list = weather["day_of_week"]
        time_list = weather["time"]
        temperature_list = weather["temperature"]
        weather_type_list = weather["weather_type"]

        if response.status_code == 200:
            for day in data["list"][:7]:
                date = datetime.strptime(day["dt_txt"], "%Y-%m-%d %H:%M:%S")
                day_of_week = RU_DAYS[date.weekday()]
                time = date.time()
                temperature = int(day["main"]["temp"])
                try:
                    weather_type_en = day["weather"][0]["main"]
                    weather_type = Translations.weather_translations[weather_type_en]
                except KeyError:
                    weather_type = "Неизвестно"
                day_of_week_list.append(day_of_week)
                time_list.append(time)
                temperature_list.append(temperature)
                weather_type_list.append(weather_type)

            logger.info(f"Получены данные о погоде: \n {weather}")
            return day_of_week_list, time_list, temperature_list, weather_type_list

        if response.status_code != 200:
            raise ValueError(f"Ошибка API: {response.status_code} - {response.text}")

        print("Ошибка при получении данных:", response.status_code)

    def _get_json(self, url: str) -> dict:
        """Запрашивает JSON по URL с таймаутом.

        :raises ValueError: если API ответил не 200.
        """
        response = self.http.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
        if response.status_code != 200:
            raise ValueError(f"Ошибка API: {response.status_code} - {response.text}")
        return response.json()

    @staticmethod
    def _parse_point(item: dict) -> dict:
        """Извлекает погодные поля из точки ответа OpenWeatherMap."""
        weather_en = item["weather"][0]["main"]
        return {
            "temperature": int(item["main"]["temp"]),
            "feels_like": int(item["main"]["feels_like"]),
            "humidity": item["main"]["humidity"],
            "wind_speed": round(item["wind"]["speed"], 1),
            "weather_type": Translations.weather_translations.get(weather_en, "Неизвестно"),
        }
