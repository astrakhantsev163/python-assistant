from datetime import date

import pytest
from pydantic import ValidationError

from db.cruds import crud_purchases
from db.schemas.schema_purchases import (
    CHARGE_SEGMENTS,
    PurchaseChargeUpdate,
    PurchaseItemData,
)


def make_data(name="Соль", purchase_date=date(2026, 12, 1)):
    return PurchaseItemData(name=name, last_purchase_date=purchase_date)


def test_create_item_starts_full_and_is_listed(session):
    item = crud_purchases.create_item(session, make_data("Соль"))

    assert item.id is not None
    assert item.charge_level == CHARGE_SEGMENTS
    assert [i.name for i in crud_purchases.get_items(session)] == ["Соль"]


def test_get_items_keeps_insertion_order(session):
    crud_purchases.create_item(session, make_data("Масло"))
    crud_purchases.create_item(session, make_data("Мука"))

    assert [i.name for i in crud_purchases.get_items(session)] == ["Масло", "Мука"]


def test_get_low_items_returns_only_levels_below_two_sorted_by_level(session):
    full = crud_purchases.create_item(session, make_data("Полная"))
    one = crud_purchases.create_item(session, make_data("Один"))
    zero = crud_purchases.create_item(session, make_data("Пусто"))
    two = crud_purchases.create_item(session, make_data("Два"))
    crud_purchases.set_charge_level(session, one.id, 1)
    crud_purchases.set_charge_level(session, zero.id, 0)
    crud_purchases.set_charge_level(session, two.id, 2)

    low = crud_purchases.get_low_items(session)

    assert [i.id for i in low] == [zero.id, one.id]
    assert full.id not in [i.id for i in low]


def test_get_low_items_is_empty_when_stock_is_enough(session):
    crud_purchases.create_item(session, make_data("Соль"))

    assert crud_purchases.get_low_items(session) == []


def test_set_charge_level_updates_item(session):
    item = crud_purchases.create_item(session, make_data())

    updated = crud_purchases.set_charge_level(session, item.id, 2)

    assert updated.charge_level == 2
    assert crud_purchases.get_item_by_id(session, item.id).charge_level == 2


def test_set_charge_level_returns_none_for_missing_item(session):
    assert crud_purchases.set_charge_level(session, 999, 1) is None


def test_update_item_changes_name_and_date(session):
    item = crud_purchases.create_item(session, make_data("Соль"))

    updated = crud_purchases.update_item(
        session, item.id, make_data("Сахар", date(2026, 11, 20))
    )

    assert updated.name == "Сахар"
    assert updated.last_purchase_date == date(2026, 11, 20)


def test_update_item_returns_none_for_missing_item(session):
    assert crud_purchases.update_item(session, 999, make_data()) is None


def test_delete_item_removes_it(session):
    item = crud_purchases.create_item(session, make_data())

    deleted = crud_purchases.delete_item(session, item.id)

    assert deleted is not None
    assert crud_purchases.get_item_by_id(session, item.id) is None


def test_delete_item_returns_none_for_missing_item(session):
    assert crud_purchases.delete_item(session, 999) is None


def test_item_data_strips_name_and_rejects_empty():
    assert make_data("  Соль  ").name == "Соль"
    with pytest.raises(ValidationError):
        make_data("   ")


def test_charge_update_rejects_out_of_range_levels():
    assert PurchaseChargeUpdate(charge_level=0).charge_level == 0
    with pytest.raises(ValidationError):
        PurchaseChargeUpdate(charge_level=CHARGE_SEGMENTS + 1)
    with pytest.raises(ValidationError):
        PurchaseChargeUpdate(charge_level=-1)
