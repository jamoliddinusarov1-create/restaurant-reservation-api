import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app
from app.models.restaurant import Restaurant
from app.models.table import Table
from tests.test_reservations import URL, payload

# SQLite qatorni qulflashni bilmaydi, shuning uchun bu test PostgreSQL talab qiladi
POSTGRES_URL = os.environ.get("TEST_POSTGRES_URL")
ATTEMPTS = 8


@pytest.mark.skipif(not POSTGRES_URL, reason="TEST_POSTGRES_URL berilmagan")
def test_simultaneous_requests_book_table_once():
    engine = create_engine(POSTGRES_URL, pool_size=ATTEMPTS)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    def override():
        with Session() as session:
            yield session

    app.dependency_overrides[get_db] = override
    try:
        with Session() as session:
            restaurant = Restaurant(name="Test", address="Toshkent")
            restaurant.tables = [Table(table_number="1", seats=4)]
            session.add(restaurant)
            session.commit()
            data = payload(restaurant.tables[0], 18, 20)

        client = TestClient(app)
        user = {"email": "ali@example.com", "password": "parol12345"}
        client.post("/api/v1/auth/register", json=user)
        token = client.post(
            "/api/v1/auth/login",
            data={"username": user["email"], "password": user["password"]},
        ).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        barrier = Barrier(ATTEMPTS)

        def book(_):
            barrier.wait()
            return TestClient(app).post(URL, json=data, headers=headers).status_code

        with ThreadPoolExecutor(ATTEMPTS) as pool:
            codes = sorted(pool.map(book, range(ATTEMPTS)))
        assert codes == [201] + [400] * (ATTEMPTS - 1)
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
