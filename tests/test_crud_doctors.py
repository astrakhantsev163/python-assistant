from db.cruds import crud_doctors
from db.schemas.schema_doctors import DoctorCreate


def make_doctor(full_name="Иванов Иван"):
    return DoctorCreate(
        full_name=full_name,
        specialization="Терапевт",
        price="1500 ₽",
        address="ул. Ленина, 1",
    )


def test_create_doctor_returns_persisted_model(session):
    doctor = crud_doctors.create_doctor(session, make_doctor())

    assert doctor.id is not None
    assert doctor.full_name == "Иванов Иван"


def test_get_doctors_returns_column_lists(session):
    first = crud_doctors.create_doctor(session, make_doctor("Первый"))
    second = crud_doctors.create_doctor(session, make_doctor("Второй"))

    ids, names, specializations, prices, addresses = crud_doctors.get_doctors(session)

    assert ids == [first.id, second.id]
    assert names == ["Первый", "Второй"]
    assert specializations == ["Терапевт", "Терапевт"]
    assert prices == ["1500 ₽", "1500 ₽"]
    assert addresses == ["ул. Ленина, 1", "ул. Ленина, 1"]


def test_get_doctor_by_id(session):
    doctor = crud_doctors.create_doctor(session, make_doctor())

    assert crud_doctors.get_doctor_by_id(session, doctor.id).full_name == "Иванов Иван"
    assert crud_doctors.get_doctor_by_id(session, 9999) is None


def test_update_doctor(session):
    doctor = crud_doctors.create_doctor(session, make_doctor())

    updated = crud_doctors.update_doctor(
        session, doctor.id, make_doctor("Петров Пётр")
    )

    assert updated.id == doctor.id
    assert updated.full_name == "Петров Пётр"


def test_update_missing_doctor_returns_none(session):
    assert crud_doctors.update_doctor(session, 9999, make_doctor()) is None


def test_delete_doctor(session):
    doctor = crud_doctors.create_doctor(session, make_doctor())

    deleted = crud_doctors.delete_doctor(session, doctor.id)

    assert deleted.id == doctor.id
    assert crud_doctors.get_doctor_by_id(session, doctor.id) is None


def test_delete_missing_doctor_returns_none(session):
    assert crud_doctors.delete_doctor(session, 9999) is None
