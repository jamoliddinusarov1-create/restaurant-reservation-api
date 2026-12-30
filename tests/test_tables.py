import pytest

from app.models.restaurant import Restaurant
from app.models.user import User

URL = "/api/v1/tables/"


@pytest.fixture
def admin(db, login):
    headers = login("admin@example.com")
    db.query(User).filter(User.email == "admin@example.com").update(
        {"is_superuser": True}
    )
    db.commit()
    return headers


@pytest.mark.parametrize("seats, expected", [(4, 201), (1, 201), (0, 422), (-2, 422)])
def test_table_seats_must_be_positive(client, table, admin, seats, expected):
    data = {"table_number": "2", "seats": seats, "restaurant_id": table.restaurant_id}
    assert client.post(URL, json=data, headers=admin).status_code == expected


def test_regular_user_cannot_add_table(client, table, login):
    data = {"table_number": "2", "seats": 4, "restaurant_id": table.restaurant_id}
    response = client.post(URL, json=data, headers=login("ali@example.com"))
    assert response.status_code == 403


def test_duplicate_table_number_is_rejected(client, db, table, admin):
    other = Restaurant(name="Boshqa", address="Samarqand")
    db.add(other)
    db.commit()

    data = {"table_number": table.table_number, "seats": 4}
    same = {**data, "restaurant_id": table.restaurant_id}
    assert client.post(URL, json=same, headers=admin).status_code == 400
    # Boshqa restoranda xuddi shu raqam ishlatilishi mumkin
    elsewhere = {**data, "restaurant_id": other.id}
    assert client.post(URL, json=elsewhere, headers=admin).status_code == 201
