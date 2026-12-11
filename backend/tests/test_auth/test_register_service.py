import app.database.database as database_module
from app.database.database import get_connection, initialize_database
from app.services.auth_service import register_user


def test_register_user_saves_hashed_password(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        tmp_path / "test.db",
    )

    initialize_database()

    user = register_user(
        name="Service Test",
        email="service@example.com",
        password="SecurePass123",
    )

    connection = get_connection()

    try:
        saved_user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            ("service@example.com",),
        ).fetchone()

        assert saved_user is not None
        assert saved_user["name"] == "Service Test"
        assert saved_user["password_hash"] != "SecurePass123"
        assert user["email"] == "service@example.com"
        assert "password_hash" not in user
    finally:
        connection.close()