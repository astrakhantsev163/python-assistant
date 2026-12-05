from pydantic import BaseModel, ConfigDict


class DoctorBase(BaseModel):
    """Общие поля доктора."""

    full_name: str
    specialization: str
    price: str
    address: str


class DoctorCreate(DoctorBase):
    """Данные для создания или обновления доктора."""

    full_name: str
    specialization: str
    price: str
    address: str


class Doctor(DoctorBase):
    """Доктор с идентификатором."""

    id: int

    model_config = ConfigDict(from_attributes=True)
