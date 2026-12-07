from datetime import date
from functools import wraps
from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from config import City
from db.cruds import crud_doctors

templates = Jinja2Templates(directory=Path(__file__).parent.parent / "templates")


def render_main_template(template_name: str):
    """Рендерит главную страницу из dict-контекста роутера."""

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            request: Request = kwargs.get("request")
            if not request:
                raise ValueError("Объект Request не был получен")
            data = await func(*args, **kwargs)
            if not isinstance(data, dict):
                raise ValueError(
                    "Функция должна возвращать словарь с данными для контекста."
                )
            cookies = data.pop("cookies", {})
            context = {
                "request": request,
                "today": date.today().strftime("%d.%m.%Y"),
                "city_choices": City.choices_ru(),
                "selected_city": data.get("selected_city"),
                "header": kwargs.get("header"),
                **data,
            }
            response = templates.TemplateResponse(request, template_name, context)
            for key, value in cookies.items():
                response.set_cookie(key=key, value=value)
            return response

        return wrapper

    return decorator


def render_doctors(template_name: str, skip: int = 0, limit: int = 25):
    """Рендерит страницу докторов, используя сессию из Depends(get_db)."""

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            request: Request = kwargs.get("request")
            if not request:
                raise ValueError("Объект Request не был получен")
            db: Session | None = kwargs.get("db")
            if db is None:
                raise ValueError("Сессия БД не была получена")
            doctors_data = await func(*args, **kwargs)
            if not isinstance(doctors_data, dict):
                raise ValueError(
                    "Функция должна возвращать словарь с данными для контекста."
                )
            (
                doctor_id,
                full_name,
                specialization,
                price,
                address,
            ) = crud_doctors.get_doctors(db, skip=skip, limit=limit)
            context = {
                "request": request,
                "doctors": list(zip(doctor_id, full_name, specialization, price, address)),
                "header": kwargs.get("header"),
                **doctors_data,
            }
            return templates.TemplateResponse(request, template_name, context)

        return wrapper

    return decorator
