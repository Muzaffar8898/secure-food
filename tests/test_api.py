
import os
os.environ.setdefault(
    "JWT_SECRET",
    "test-only-secret-key-12345678901234567890"
)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestSession = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False
    )

    Base.metadata.create_all(engine)

    def override_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)


def register(client, email):
    return client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "StrongCustomerPassword123!"
        }
    )


def login(client, email):
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "StrongCustomerPassword123!"
        }
    )
    return response.json()["access_token"]


def test_health(client):
    assert client.get("/health/live").status_code == 200


def test_registration(client):
    response = register(client, "a@example.com")
    assert response.status_code == 201
    assert response.json()["role"] == "customer"


def test_duplicate_registration(client):
    register(client, "a@example.com")
    response = register(client, "a@example.com")
    assert response.status_code == 409


def test_wrong_password(client):
    register(client, "a@example.com")

    response = client.post(
        "/auth/login",
        json={
            "email": "a@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_order_requires_authentication(client):
    response = client.post(
        "/orders",
        json={
            "restaurant_id": "R1",
            "item_name": "Pizza",
            "quantity": 1
        }
    )

    assert response.status_code == 401


def test_invalid_quantity(client):
    register(client, "a@example.com")
    token = login(client, "a@example.com")

    response = client.post(
        "/orders",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "restaurant_id": "R1",
            "item_name": "Pizza",
            "quantity": 0
        }
    )

    assert response.status_code == 422


def test_customer_cannot_access_other_order(client):
    register(client, "a@example.com")
    register(client, "b@example.com")

    token_a = login(client, "a@example.com")
    token_b = login(client, "b@example.com")

    order = client.post(
        "/orders",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "restaurant_id": "R1",
            "item_name": "Pizza",
            "quantity": 1
        }
    )

    order_id = order.json()["id"]

    response = client.get(
        f"/orders/{order_id}",
        headers={"Authorization": f"Bearer {token_b}"}
    )

    assert response.status_code == 404
