def test_login_valid_credentials_returns_access_token(client):
    user_data = {
        "name": "Login Test",
        "email": "login@example.com",
        "password": "SecurePass123",
    }

    client.post(
        "/api/auth/register",
        json=user_data,
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"],
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"



def test_login_invalid_password_returns_401(client):
    user_data = {
        "name": "Login Test",
        "email": "wrongpass@example.com",
        "password": "SecurePass123",
    }

    client.post(
        "/api/auth/register",
        json=user_data,
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": user_data["email"],
            "password": "WrongPassword123",
        },
    )

    assert response.status_code == 401
