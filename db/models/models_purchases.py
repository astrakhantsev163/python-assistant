from sqlalchemy import Column, Date, Integer, String

from db.postgres import Base


class PurchaseItem(Base):
    """Позиция закупки (таблица purchase_items)."""

    __tablename__ = "purchase_items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    charge_level = Column(Integer, nullable=False, default=5)
    last_purchase_date = Column(Date, nullable=False)
