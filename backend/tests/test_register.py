import pytest
from fastapi.testclient import TestClient

from main import app
from database import database as database_module


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        tmp_path / "test_events.db",
    )

    database_module.initialize_database()

    return TestClient(app)


def test_register_valid_user_returns_user_details(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "SecurePass123",
        },
    )

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["name"] == "Test User"
    assert response_data["email"] == "test@example.com"
    assert "password" not in response_data
    assert "password_hash" not in response_data


def test_register_duplicate_email_returns_conflict(client):
    user_data = {
        "name": "Duplicate Test",
        "email": "duplicate@example.com",
        "password": "SecurePass123",
    }

    first_response = client.post(
        "/api/auth/register",
        json=user_data,
    )

    second_response = client.post(
        "/api/auth/register",
        json=user_data,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_register_empty_name_returns_validation_error(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "",
            "email": "test@example.com",
            "password": "SecurePass123",
        },
    )


    assert response.status_code == 422


def test_register_short_password_returns_validation_error(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "short@example.com",
            "password": "123",
        },
    )

    assert response.status_code == 422


def test_register_invalid_email_returns_validation_error(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "invalid-email",
            "password": "SecurePass123",
        },
    )

    assert response.status_code == 422