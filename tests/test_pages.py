import re
from datetime import date

from db.cruds import crud_doctors, crud_purchases
from db.schemas.schema_doctors import DoctorCreate
from db.schemas.schema_purchases import PurchaseItemData


def make_payload(full_name="Иванов Иван"):
    return {
        "full_name": full_name,
        "specialization": "Терапевт",
        "price": "1500 ₽",
        "address": "ул. Ленина, 1",
    }


def make_purchase(name):
    return PurchaseItemData(name=name, last_purchase_date=date(2026, 12, 1))


def test_index_page_shows_header_weather_and_rates(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Санкт-Петербург" in response.text
    assert "Ясно" in response.text
    assert "90.0" in response.text


def test_index_page_shows_empty_low_stock_message(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Всего хватает. Закупка не требуется" in response.text


def test_index_page_lists_items_running_low(client, session):
    crud_purchases.create_item(session, make_purchase("Мука"))
    low = crud_purchases.create_item(session, make_purchase("Соль"))
    crud_purchases.set_charge_level(session, low.id, 1)

    response = client.get("/")

    assert response.status_code == 200
    assert "Соль" in response.text
    assert "Мука" not in response.text
    assert "Всего хватает" not in response.text


def test_purchase_page_shows_title_and_active_menu_item(client):
    response = client.get("/purchase/")

    assert response.status_code == 200
    assert "<h1>Закупка</h1>" in response.text
    assert 'href="/purchase/" class="is-active"' in response.text
    assert "Санкт-Петербург" in response.text


def test_header_is_shown_on_doctors_page(client):
    response = client.get("/doctors/")

    assert response.status_code == 200
    assert "Санкт-Петербург" in response.text
    assert "USD 90.0" in response.text


def test_header_uses_city_from_cookie(client):
    client.cookies.set("selected_city", "Moscow")

    response = client.get("/")

    assert "Москва" in response.text


def test_header_falls_back_to_default_city_for_unknown_cookie(client):
    client.cookies.set("selected_city", "Atlantis")

    response = client.get("/")

    assert "Санкт-Петербург" in response.text


def test_weather_popup_shows_forecast_and_rates(client):
    response = client.get("/")

    assert 'id="weather-modal"' in response.text
    assert "Прогноз на 21 час" in response.text
    assert "Ощущается как 0°C" in response.text
    assert "Облачно" in response.text
    assert 'value="Saint Petersburg" selected' in response.text
    assert "Москва</option>" in response.text


def test_weather_popup_selects_city_from_cookie(client):
    client.cookies.set("selected_city", "Moscow")

    response = client.get("/doctors/")

    assert 'value="Moscow" selected' in response.text
    assert 'id="weather-modal"' in response.text


def test_popup_shows_placeholder_when_forecast_fails(client, app):
    class BrokenForecastWeather:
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
            raise RuntimeError("нет прогноза")

    app.state.weather_factory = BrokenForecastWeather

    response = client.get("/")

    assert "Прогноз сейчас недоступен" in response.text


def test_health_endpoint_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index_page_survives_weather_failure(client, app):
    class BrokenWeather:
        def __init__(self, city):
            self.city = city

        def get_current(self):
            raise RuntimeError("нет погоды")

    app.state.weather_factory = BrokenWeather

    response = client.get("/")

    assert response.status_code == 200
    assert ">—</span>" in response.text
    assert "90.0" in response.text


def test_header_weather_failure_is_not_cached(client, app):
    class FlakyWeather:
        attempts = 0

        def __init__(self, city):
            self.city = city

        def get_current(self):
            FlakyWeather.attempts += 1
            if FlakyWeather.attempts == 1:
                raise RuntimeError("нет погоды")
            return {
                "temperature": 5,
                "feels_like": 3,
                "humidity": 60,
                "wind_speed": 2.0,
                "weather_type": "Облачно",
            }

        def get_forecast(self):
            return []

    app.state.weather_factory = FlakyWeather
    first = client.get("/")
    second = client.get("/")

    assert ">—</span>" in first.text
    assert "5°C" in second.text


def test_doctors_page_lists_saved_doctors(client, session):
    crud_doctors.create_doctor(session, DoctorCreate(**make_payload("Доктор Из Базы")))

    response = client.get("/doctors/")

    assert response.status_code == 200
    assert "Доктор Из Базы" in response.text


def test_add_doctor_escapes_html(client):
    response = client.post("/doctors/add-doctor", data=make_payload("<b>Олег</b>"))

    assert response.status_code == 200
    assert "&lt;b&gt;Олег&lt;/b&gt;" in response.text
    assert "<b>Олег</b>" not in response.text


def test_add_and_delete_doctor(client, session):
    name = "Доктор На Удаление"
    response = client.post("/doctors/add-doctor", data=make_payload(name))

    assert response.status_code == 200
    assert name in response.text

    match = re.search(
        rf'data-doctor-id="(\d+)"\s+data-doctor-name="{name}"', response.text
    )
    assert match is not None

    deleted = client.post(
        "/doctors/delete-doctor", data={"doctor_id": match.group(1)}
    )

    assert deleted.status_code == 200
    assert name not in deleted.text
    assert crud_doctors.get_doctor_by_id(session, int(match.group(1))) is None


def test_update_doctor_changes_card(client, session):
    doctor = crud_doctors.create_doctor(session, DoctorCreate(**make_payload("Старое Имя")))

    response = client.post(
        "/doctors/update-doctor",
        data={**make_payload("Новое Имя"), "doctor_id": str(doctor.id)},
    )

    assert response.status_code == 200
    assert "Новое Имя" in response.text
    assert "Старое Имя" not in response.text
    assert f'data-doctor-id="{doctor.id}"' in response.text


def test_update_doctor_requires_id(client):
    response = client.post("/doctors/update-doctor", data=make_payload("Иванов"))

    assert response.status_code == 422


def test_add_doctor_requires_fields(client):
    response = client.post("/doctors/add-doctor", data={"full_name": "Иванов Иван"})

    assert response.status_code == 422
