from config import City, Settings, Translations, build_database_url


def test_choices_ru_contains_all_cities():
    assert len(City.choices_ru()) == len(list(City))
    assert "Москва" in City.choices_ru()


def test_city_names_roundtrip():
    assert City.get_en_name_by_ru("Москва") == "Moscow"
    assert City.get_ru_name_by_en("Moscow") == "Москва"


def test_unknown_city_returns_none():
    assert City.get_en_name_by_ru("Атлантида") is None
    assert City.get_ru_name_by_en("Atlantis") is None


def test_weather_translations_cover_main_groups():
    for weather_type in ("Clear", "Clouds", "Rain", "Snow", "Thunderstorm", "Drizzle"):
        assert weather_type in Translations.weather_translations


def test_build_database_url_uses_psycopg2():
    settings = Settings(
        POSTGRES_USER="user",
        POSTGRES_PASS="pass",
        DB_HOST="db",
        DB_NAME="name",
    )

    assert (
        build_database_url(settings)
        == "postgresql+psycopg2://user:pass@db:5432/name"
    )
    assert build_database_url(settings, port=6543).endswith(":6543/name")
