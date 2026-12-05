from fastapi import APIRouter, Depends, Form, Request
from sqlalchemy.orm import Session

from db.cruds import crud_doctors
from db.schemas import schema_doctors
from dependencies import get_db
from utils.decorators import render_doctors

router = APIRouter(prefix="/doctors", tags=["doctors"])


@router.get("/")
@render_doctors("doctors.html")
async def get_doctors(request: Request, db: Session = Depends(get_db)):
    """Страница со списком докторов."""
    return {"request": request}


@router.post("/add-doctor")
@render_doctors("doctors.html")
async def add_doctor(
    request: Request,
    full_name: str = Form(...),
    specialization: str = Form(...),
    price: str = Form(...),
    address: str = Form(...),
    db: Session = Depends(get_db),
):
    """Добавляет доктора из данных формы."""
    doctor = schema_doctors.DoctorCreate(
        full_name=full_name, specialization=specialization, price=price, address=address
    )
    crud_doctors.create_doctor(db=db, doctor=doctor)
    return {"request": request}


@router.post("/delete-doctor")
@render_doctors("doctors.html")
async def delete_doctor(
    request: Request,
    db: Session = Depends(get_db),
    doctor_id: str = Form(...),
):
    """Удаляет доктора по id из формы."""
    crud_doctors.delete_doctor(db=db, doctor_id=doctor_id)
    return {"request": request}
