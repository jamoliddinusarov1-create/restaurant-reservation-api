import os

# Testlar haqiqiy bazaga tegmasligi uchun sozlamalar app import qilinishidan oldin beriladi
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret-key"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.core.database import Base, get_db
from app.main import app as fastapi_app
from app.models.restaurant import Restaurant
from app.models.table import Table
from app.models.user import User


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture
def client(db):
    fastapi_app.dependency_overrides[get_db] = lambda: db
    yield TestClient(fastapi_app)
    fastapi_app.dependency_overrides.clear()


@pytest.fixture
def table(db):
    restaurant = Restaurant(name="Test", address="Toshkent")
    db.add(restaurant)
    db.commit()
    table = Table(table_number="1", seats=4, restaurant_id=restaurant.id)
    db.add(table)
    db.commit()
    return table


@pytest.fixture
def login(client):
    def _login(email):
        user = {"email": email, "password": "parol12345"}
        response = client.post("/api/v1/auth/register", json=user)
        assert response.status_code == 201
        response = client.post(
            "/api/v1/auth/login",
            data={"username": email, "password": user["password"]},
        )
        assert response.status_code == 200
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return _login


@pytest.fixture
def admin(db, login):
    headers = login("admin@example.com")
    db.query(User).filter(User.email == "admin@example.com").update(
        {"is_superuser": True}
    )
    db.commit()
    return headers
