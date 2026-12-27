import pytest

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
