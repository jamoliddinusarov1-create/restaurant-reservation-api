from datetime import datetime, timedelta

from app.models.table import Table

import pytest

URL = "/api/v1/reservations/"
DAY = (datetime.now() + timedelta(days=1)).replace(
    hour=0, minute=0, second=0, microsecond=0
)


def payload(table, start, end, day=DAY):
    return {
        "table_id": table.id,
        "start_time": (day + timedelta(hours=start)).isoformat(),
        "end_time": (day + timedelta(hours=end)).isoformat(),
    }


def test_reservation_requires_login(client, table):
    assert client.post(URL, json=payload(table, 18, 20)).status_code == 401


def test_create_reservation(client, table, login):
    headers = login("ali@example.com")
    response = client.post(URL, json=payload(table, 18, 20), headers=headers)
    assert response.status_code == 201
    assert response.json()["status"] == "confirmed"
    assert len(client.get(URL + "my", headers=headers).json()) == 1


@pytest.mark.parametrize(
    "start, end, expected",
    [
        (18, 20, 400),  # aynan bir xil vaqt
        (17, 19, 400),  # boshiga to'g'ri keladi
        (19, 21, 400),  # oxiriga to'g'ri keladi
        (17, 21, 400),  # to'liq qamrab oladi
        (16, 18, 201),  # undan oldin tugaydi
        (20, 22, 201),  # undan keyin boshlanadi
    ],
)
def test_overlapping_reservations(client, table, login, start, end, expected):
    first = login("ali@example.com")
    second = login("vali@example.com")
    assert client.post(URL, json=payload(table, 18, 20), headers=first).status_code == 201
    response = client.post(URL, json=payload(table, start, end), headers=second)
    assert response.status_code == expected


def test_past_reservation_is_rejected(client, table, login):
    data = payload(table, 18, 20, day=DAY - timedelta(days=7))
    response = client.post(URL, json=data, headers=login("ali@example.com"))
    assert response.status_code == 400


def test_end_before_start_is_rejected(client, table, login):
    response = client.post(
        URL, json=payload(table, 20, 18), headers=login("ali@example.com")
    )
    assert response.status_code == 400


def test_available_hides_booked_table(client, table, login):
    data = payload(table, 18, 20)
    params = {
        "restaurant_id": table.restaurant_id,
        "start_time": data["start_time"],
        "end_time": data["end_time"],
    }
    assert len(client.get(URL + "available", params=params).json()) == 1
    client.post(URL, json=data, headers=login("ali@example.com"))
    assert client.get(URL + "available", params=params).json() == []


def test_other_user_cannot_change_status(client, table, login):
    owner = login("ali@example.com")
    other = login("vali@example.com")
    booking = client.post(URL, json=payload(table, 18, 20), headers=owner).json()
    response = client.patch(
        f"{URL}{booking['id']}/status", json={"status": "cancelled"}, headers=other
    )
    assert response.status_code == 403


def test_cancelled_booking_cannot_be_reconfirmed_when_table_is_taken(
    client, table, login
):
    first = login("ali@example.com")
    second = login("vali@example.com")
    data = payload(table, 18, 20)
    booking = client.post(URL, json=data, headers=first).json()
    status_url = f"{URL}{booking['id']}/status"

    response = client.patch(status_url, json={"status": "cancelled"}, headers=first)
    assert response.status_code == 200
    assert client.post(URL, json=data, headers=second).status_code == 201

    response = client.patch(status_url, json={"status": "confirmed"}, headers=first)
    assert response.status_code == 400


def test_available_returns_404_for_unknown_restaurant(client, table):
    data = payload(table, 18, 20)
    params = {
        "restaurant_id": table.restaurant_id + 1,
        "start_time": data["start_time"],
        "end_time": data["end_time"],
    }
    assert client.get(URL + "available", params=params).status_code == 404


def test_same_moment_in_different_timezones_conflicts(client, table, login):
    data = payload(table, 18, 20)
    tashkent = {
        **data,
        "start_time": data["start_time"] + "+05:00",
        "end_time": data["end_time"] + "+05:00",
    }
    in_utc = payload(table, 13, 15)
    in_utc = {
        **in_utc,
        "start_time": in_utc["start_time"] + "+00:00",
        "end_time": in_utc["end_time"] + "+00:00",
    }
    response = client.post(URL, json=tashkent, headers=login("ali@example.com"))
    assert response.status_code == 201
    assert response.json()["start_time"] == data["start_time"]

    second = login("vali@example.com")
    assert client.post(URL, json=in_utc, headers=second).status_code == 400
    # Mintaqasiz vaqt Toshkent vaqti deb olinadi
    assert client.post(URL, json=data, headers=second).status_code == 400


def test_mixed_timezone_formats_are_accepted(client, table, login):
    data = payload(table, 18, 20)
    data["start_time"] += "+05:00"
    response = client.post(URL, json=data, headers=login("ali@example.com"))
    assert response.status_code == 201


def test_available_filters_by_guests_and_bookings(client, db, table, login):
    big = Table(table_number="2", seats=8, restaurant_id=table.restaurant_id)
    small = Table(table_number="3", seats=2, restaurant_id=table.restaurant_id)
    db.add_all([big, small])
    db.commit()

    def numbers(guests):
        data = payload(table, 18, 20)
        params = {
            "restaurant_id": table.restaurant_id,
            "start_time": data["start_time"],
            "end_time": data["end_time"],
            "guests": guests,
        }
        response = client.get(URL + "available", params=params)
        return [t["table_number"] for t in response.json()]

    assert numbers(1) == ["3", "1", "2"]
    assert numbers(3) == ["1", "2"]
    client.post(URL, json=payload(table, 19, 21), headers=login("ali@example.com"))
    assert numbers(3) == ["2"]
    assert numbers(9) == []


def test_admin_sees_restaurant_reservations_by_day(client, table, login, admin):
    user = login("ali@example.com")
    late = payload(table, 20, 21)
    early = payload(table, 12, 13)
    for data in (late, early):
        assert client.post(URL, json=data, headers=user).status_code == 201

    url = f"{URL}restaurant/{table.restaurant_id}"
    day = early["start_time"][:10]
    starts = [r["start_time"] for r in client.get(url, params={"day": day}, headers=admin).json()]
    assert starts == [early["start_time"], late["start_time"]]
    assert client.get(url, params={"day": "2020-01-01"}, headers=admin).json() == []
    assert len(client.get(url, headers=admin).json()) == 2
    assert client.get(url, headers=user).status_code == 403
    # Mijozning o'z ro'yxati ham vaqt bo'yicha tartiblangan
    mine = client.get(URL + "my", headers=user).json()
    assert [r["start_time"] for r in mine] == starts
