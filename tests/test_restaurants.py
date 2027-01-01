import pytest

URL = "/api/v1/restaurants/"


@pytest.mark.parametrize(
    "params, expected",
    [
        ({}, 200),
        ({"skip": 0, "limit": 100}, 200),
        ({"skip": -1}, 422),
        ({"limit": 0}, 422),
        ({"limit": 101}, 422),
    ],
)
def test_pagination_limits(client, table, params, expected):
    assert client.get(URL, params=params).status_code == expected


def test_admin_can_edit_part_of_restaurant(client, table, admin):
    url = f"{URL}{table.restaurant_id}"
    response = client.patch(url, json={"phone_number": "+998901234567"}, headers=admin)
    assert response.status_code == 200
    assert response.json()["phone_number"] == "+998901234567"
    assert response.json()["name"] == "Test"
    assert client.patch(url, json={"name": None}, headers=admin).status_code == 422
    assert client.patch(f"{URL}999", json={}, headers=admin).status_code == 404


def test_regular_user_cannot_edit_restaurant(client, table, login):
    response = client.patch(
        f"{URL}{table.restaurant_id}", json={"name": "x"}, headers=login("ali@example.com")
    )
    assert response.status_code == 403
