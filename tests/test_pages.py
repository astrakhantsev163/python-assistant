import re

from db.cruds import crud_doctors
from db.schemas.schema_doctors import DoctorCreate


def make_payload(full_name="Иванов Иван"):
    return {
        "full_name": full_name,
        "specialization": "Терапевт",
        "price": "1500 ₽",
        "address": "ул. Ленина, 1",
    }


def test_index_page_renders_weather_and_rates(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Ваш персональный помощник" in response.text
    assert "Понедельник" in response.text
    assert "Ясно" in response.text
    assert "90.0" in response.text


def test_health_endpoint_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_weather_page_selects_city(client):
    response = client.get("/weather", params={"city": "Москва"})

    assert response.status_code == 200
    assert "Выбран город: Москва" in response.text
    assert response.cookies.get("selected_city") == "Moscow"


def test_index_page_survives_weather_failure(client, app):
    class BrokenWeather:
        def __init__(self, city):
            self.city = city

        def get_weather_for_21_hours(self):
            raise RuntimeError("нет погоды")

    app.state.weather_factory = BrokenWeather

    response = client.get("/")

    assert response.status_code == 200
    assert "90.0" in response.text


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


def test_add_doctor_requires_fields(client):
    response = client.post("/doctors/add-doctor", data={"full_name": "Иванов Иван"})

    assert response.status_code == 422
