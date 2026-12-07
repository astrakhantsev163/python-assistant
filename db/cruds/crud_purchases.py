from sqlalchemy.orm import Session

from db.models import models_purchases
from db.schemas import schema_purchases

DEFAULT_CHARGE_LEVEL = schema_purchases.CHARGE_SEGMENTS
LOW_CHARGE_LEVEL = 1


def create_item(db: Session, data: schema_purchases.PurchaseItemData):
    """Создаёт позицию с полным зарядом и возвращает сохранённую запись."""
    db_item = models_purchases.PurchaseItem(
        name=data.name,
        last_purchase_date=data.last_purchase_date,
        charge_level=DEFAULT_CHARGE_LEVEL,
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def get_items(db: Session):
    """Возвращает все позиции в порядке добавления."""
    return (
        db.query(models_purchases.PurchaseItem)
        .order_by(models_purchases.PurchaseItem.id)
        .all()
    )


def get_low_items(db: Session, max_level: int = LOW_CHARGE_LEVEL):
    """Возвращает позиции с уровнем заряда не выше max_level: сначала самые низкие."""
    return (
        db.query(models_purchases.PurchaseItem)
        .filter(models_purchases.PurchaseItem.charge_level <= max_level)
        .order_by(
            models_purchases.PurchaseItem.charge_level,
            models_purchases.PurchaseItem.id,
        )
        .all()
    )


def get_item_by_id(db: Session, item_id: int):
    """Возвращает позицию по id или None."""
    return (
        db.query(models_purchases.PurchaseItem)
        .filter(models_purchases.PurchaseItem.id == item_id)
        .first()
    )


def update_item(db: Session, item_id: int, data: schema_purchases.PurchaseItemData):
    """Обновляет название и дату; возвращает запись или None, если её нет."""
    db_item = get_item_by_id(db, item_id)
    if db_item:
        db_item.name = data.name
        db_item.last_purchase_date = data.last_purchase_date
        db.commit()
        db.refresh(db_item)
    return db_item


def set_charge_level(db: Session, item_id: int, charge_level: int):
    """Задаёт уровень заряда; возвращает запись или None, если её нет."""
    db_item = get_item_by_id(db, item_id)
    if db_item:
        db_item.charge_level = charge_level
        db.commit()
        db.refresh(db_item)
    return db_item


def delete_item(db: Session, item_id: int):
    """Удаляет позицию и возвращает удалённую запись или None."""
    db_item = get_item_by_id(db, item_id)
    if db_item:
        db.delete(db_item)
        db.commit()
    return db_item
