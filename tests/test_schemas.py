import pytest
from pydantic import ValidationError

from db.models.models_doctors import Doctor as DoctorModel
from db.schemas.schema_doctors import Doctor, DoctorCreate


def make_payload():
    return {
        "full_name": "Иванов Иван",
        "specialization": "Терапевт",
        "price": "1500 ₽",
        "address": "ул. Ленина, 1",
    }


def test_doctor_create_accepts_full_payload():
    doctor = DoctorCreate(**make_payload())
    assert doctor.full_name == "Иванов Иван"


def test_doctor_create_requires_all_fields():
    with pytest.raises(ValidationError):
        DoctorCreate(full_name="Иванов Иван")


def test_doctor_schema_reads_orm_model():
    model = DoctorModel(id=1, **make_payload())
    doctor = Doctor.model_validate(model)
    assert doctor.id == 1
    assert doctor.specialization == "Терапевт"
