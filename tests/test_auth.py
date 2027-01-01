import pytest

from app.models.user import User

EMAIL = "ali@example.com"


@pytest.fixture
def inactive_user(db, login):
    headers = login(EMAIL)
    db.query(User).filter(User.email == EMAIL).update({"is_active": False})
    db.commit()
    return headers


def test_inactive_user_cannot_login(client, inactive_user):
    response = client.post(
        "/api/v1/auth/login", data={"username": EMAIL, "password": "parol12345"}
    )
    assert response.status_code == 403


def test_old_token_of_inactive_user_is_rejected(client, inactive_user):
    response = client.get("/api/v1/reservations/my", headers=inactive_user)
    assert response.status_code == 401


@pytest.mark.parametrize("password", ["", "qisqa", "a" * 73])
def test_bad_password_is_rejected(client, password):
    response = client.post(
        "/api/v1/auth/register", json={"email": EMAIL, "password": password}
    )
    assert response.status_code == 422
