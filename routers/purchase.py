from datetime import date

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from db.cruds import crud_purchases
from db.schemas import schema_purchases
from dependencies import get_db, get_header_data, require_telegram_user
from utils.decorators import render_main_template

router = APIRouter(
    prefix="/purchase",
    tags=["purchase"],
    dependencies=[Depends(require_telegram_user)],
)

PURCHASE_URL = "/purchase/"


def redirect_to_page() -> RedirectResponse:
    """Перенаправляет на страницу закупок после изменения данных."""
    return RedirectResponse(url=PURCHASE_URL, status_code=303)


def parse_item_data(
    name: str, last_purchase_date: date
) -> schema_purchases.PurchaseItemData:
    """Проверяет поля формы; при ошибке отвечает 422."""
    try:
        return schema_purchases.PurchaseItemData(
            name=name, last_purchase_date=last_purchase_date
        )
    except ValidationError as error:
        raise HTTPException(status_code=422, detail="Некорректные данные") from error


@router.get("/")
@render_main_template("purchase.html")
async def get_purchase_page(
    request: Request,
    db: Session = Depends(get_db),
    header: dict = Depends(get_header_data),
):
    """Страница «Закупка» с таблицей позиций."""
    return {"items": crud_purchases.get_items(db)}


@router.post("/add-item")
async def add_item(
    name: str = Form(...),
    last_purchase_date: date = Form(...),
    db: Session = Depends(get_db),
):
    """Добавляет позицию из формы."""
    data = parse_item_data(name, last_purchase_date)
    crud_purchases.create_item(db, data)
    return redirect_to_page()


@router.post("/update-item")
async def update_item(
    item_id: int = Form(...),
    name: str = Form(...),
    last_purchase_date: date = Form(...),
    db: Session = Depends(get_db),
):
    """Меняет название и дату позиции."""
    data = parse_item_data(name, last_purchase_date)
    crud_purchases.update_item(db, item_id, data)
    return redirect_to_page()


@router.post("/update-charge")
async def update_charge(
    item_id: int = Form(...),
    charge_level: int = Form(...),
    db: Session = Depends(get_db),
):
    """Задаёт уровень заряда позиции от 0 до 5."""
    try:
        data = schema_purchases.PurchaseChargeUpdate(charge_level=charge_level)
    except ValidationError as error:
        raise HTTPException(status_code=422, detail="Некорректный уровень") from error
    crud_purchases.set_charge_level(db, item_id, data.charge_level)
    return redirect_to_page()


@router.post("/delete-item")
async def delete_item(item_id: int = Form(...), db: Session = Depends(get_db)):
    """Удаляет позицию по id из формы."""
    crud_purchases.delete_item(db, item_id)
    return redirect_to_page()
