import logging
from enum import Enum

from pydantic_settings import BaseSettings, SettingsConfigDict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

RU_DAYS = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]


class Settings(BaseSettings):
    """Настройки из переменных окружения и .env."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    API_KEY: str | None = None
    FORECAST_URL: str = "http://api.openweathermap.org/data/2.5/forecast"
    CURRENT_URL: str = "https://api.openweathermap.org/data/2.5/weather"
    BOT_TOKEN: str | None = None
    CBR_RATES_URL: str = "https://www.cbr.ru/scripts/XML_daily.asp"
    POSTGRES_USER: str | None = None
    POSTGRES_PASS: str | None = None
    DB_HOST: str | None = None
    DB_NAME: str | None = None
    TG_ALLOWED_IDS: str = ""


settings = Settings()


def parse_user_ids(raw: str) -> frozenset[int]:
    """Разбирает строку «id1,id2» в множество Telegram user id."""
    return frozenset(int(part) for part in raw.replace(" ", "").split(",") if part)


def build_database_url(settings: Settings, port: int = 5432) -> str:
    """Собирает URL PostgreSQL с явным драйвером psycopg2."""
    return (
        f"postgresql+psycopg2://{settings.POSTGRES_USER}:{settings.POSTGRES_PASS}"
        f"@{settings.DB_HOST}:{port}/{settings.DB_NAME}"
    )


class City(Enum):
    """Справочник городов: английское и русское названия."""

    moscow = ("Moscow", "Москва")
    saint_petersburg = ("Saint Petersburg", "Санкт-Петербург")
    novosibirsk = ("Novosibirsk", "Новосибирск")
    yekaterinburg = ("Yekaterinburg", "Екатеринбург")
    kazan = ("Kazan", "Казань")
    nizhny_novgorod = ("Nizhny Novgorod", "Нижний Новгород")
    chelyabinsk = ("Chelyabinsk", "Челябинск")
    samara = ("Samara", "Самара")
    ufa = ("Ufa", "Уфа")
    krasnoyarsk = ("Krasnoyarsk", "Красноярск")
    perm = ("Perm", "Пермь")
    voronezh = ("Voronezh", "Воронеж")
    volgograd = ("Volgograd", "Волгоград")
    krasnodar = ("Krasnodar", "Краснодар")
    saratov = ("Saratov", "Саратов")
    tyumen = ("Tyumen", "Тюмень")
    tolyatti = ("Tolyatti", "Тольятти")
    izhevsk = ("Izhevsk", "Ижевск")
    barnaul = ("Barnaul", "Барнаул")
    ulyanovsk = ("Ulyanovsk", "Ульяновск")
    irkutsk = ("Irkutsk", "Иркутск")
    khabarovsk = ("Khabarovsk", "Хабаровск")
    vladivostok = ("Vladivostok", "Владивосток")
    yaroslavl = ("Yaroslavl", "Ярославль")
    makhachkala = ("Makhachkala", "Махачкала")
    yakutsk = ("Yakutsk", "Якутск")
    simferopol = ("Simferopol", "Симферополь")
    sevastopol = ("Sevastopol", "Севастополь")

    def __init__(self, en_name, ru_name):
        self.en_name = en_name
        self.ru_name = ru_name

    @classmethod
    def choices_ru(cls):
        """Возвращает список городов с русским названием."""
        return [city.value[1] for city in cls]

    @classmethod
    def get_ru_name_by_en(cls, en_name):
        """Получает русское название города по-английски."""
        for city in cls:
            if city.en_name == en_name:
                return city.ru_name
        return None

    @classmethod
    def get_en_name_by_ru(cls, ru_name):
        """Получает английское название города по-русски."""
        for city in cls:
            if city.ru_name == ru_name:
                return city.en_name
        return None


class Translations:
    """Русские подписи для типов погоды OpenWeatherMap."""

    weather_translations = {
        "Clear": "Ясно",
        "Clouds": "Облачно",
        "Rain": "Дождь",
        "Snow": "Снег",
        "Thunderstorm": "Гроза",
        "Drizzle": "Морось",
        "Mist": "Туман",
        "Smoke": "Дым",
        "Haze": "Мгла",
        "Dust": "Пыль",
        "Fog": "Туман",
        "Sand": "Песок",
        "Ash": "Пепел",
        "Squall": "Шквал",
        "Tornado": "Торнадо"
    }
