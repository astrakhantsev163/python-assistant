from datetime import date

from db.cruds import crud_purchases
from db.schemas.schema_purchases import PurchaseItemData


def add_item(client, name="Соль", purchase_date="2026-12-01"):
    return client.post(
        "/purchase/add-item",
        data={"name": name, "last_purchase_date": purchase_date},
        follow_redirects=False,
    )


def test_empty_purchase_page_shows_placeholder(client):
    response = client.get("/purchase/")

    assert response.status_code == 200
    assert "Позиций пока нет" in response.text


def test_add_item_redirects_and_shows_row(client):
    response = add_item(client, "Соль", "2026-12-01")

    assert response.status_code == 303
    assert response.headers["location"] == "/purchase/"
    page = client.get("/purchase/")
    assert "Соль" in page.text
    assert "01.12.2026" in page.text
    assert "5 из 5" in page.text


def test_add_item_rejects_empty_name(client):
    response = add_item(client, "   ")

    assert response.status_code == 422


def test_add_item_rejects_bad_date(client):
    response = client.post(
        "/purchase/add-item",
        data={"name": "Соль", "last_purchase_date": "не дата"},
        follow_redirects=False,
    )

    assert response.status_code == 422


def test_update_charge_sets_level(client, session):
    item = crud_purchases.create_item(
        session, PurchaseItemData(name="Мука", last_purchase_date=date(2026, 12, 1))
    )

    response = client.post(
        "/purchase/update-charge",
        data={"item_id": item.id, "charge_level": 2},
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert "2 из 5" in client.get("/purchase/").text


def test_update_charge_rejects_out_of_range(client, session):
    item = crud_purchases.create_item(
        session, PurchaseItemData(name="Мука", last_purchase_date=date(2026, 12, 1))
    )

    response = client.post(
        "/purchase/update-charge",
        data={"item_id": item.id, "charge_level": 6},
        follow_redirects=False,
    )

    assert response.status_code == 422


def test_full_charge_segment_points_to_one_less(client, session):
    crud_purchases.create_item(
        session, PurchaseItemData(name="Рис", last_purchase_date=date(2026, 12, 1))
    )

    page = client.get("/purchase/")

    assert 'value="4"' in page.text
    assert 'aria-label="Уровень 5"' in page.text


def test_update_item_changes_name_and_date(client, session):
    item = crud_purchases.create_item(
        session, PurchaseItemData(name="Соль", last_purchase_date=date(2026, 12, 1))
    )

    response = client.post(
        "/purchase/update-item",
        data={
            "item_id": item.id,
            "name": "Сахар",
            "last_purchase_date": "2026-11-20",
        },
        follow_redirects=False,
    )

    assert response.status_code == 303
    page = client.get("/purchase/").text
    assert "Сахар" in page
    assert "20.11.2026" in page


def test_delete_item_removes_row(client, session):
    item = crud_purchases.create_item(
        session, PurchaseItemData(name="Чай", last_purchase_date=date(2026, 12, 1))
    )

    response = client.post(
        "/purchase/delete-item", data={"item_id": item.id}, follow_redirects=False
    )

    assert response.status_code == 303
    assert crud_purchases.get_item_by_id(session, item.id) is None
    assert "Позиций пока нет" in client.get("/purchase/").text
