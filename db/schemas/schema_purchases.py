from datetime import date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

CHARGE_SEGMENTS = 5

PurchaseName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
]


class PurchaseItemData(BaseModel):
    """Название и дата последней закупки для создания или редактирования."""

    name: PurchaseName
    last_purchase_date: date


class PurchaseChargeUpdate(BaseModel):
    """Уровень заряда от 0 до CHARGE_SEGMENTS."""

    charge_level: int = Field(ge=0, le=CHARGE_SEGMENTS)


class PurchaseItem(PurchaseItemData):
    """Позиция закупки с идентификатором и уровнем заряда."""

    id: int
    charge_level: int

    model_config = ConfigDict(from_attributes=True)
