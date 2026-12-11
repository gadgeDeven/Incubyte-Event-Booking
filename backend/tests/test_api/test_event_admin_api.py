
from app.auth.token import create_access_token
from app.database.database import get_connection
from app.services.auth_service import register_user
from app.services.auth_service import get_user_by_email

def test_admin_can_create_event(client):
    admin = register_user(
        name="Event Admin",
        email="admin@example.com",
        password="adminpassword123",
    )

    connection = get_connection()
    try:
        connection.execute(
            "UPDATE users SET role = 'admin' WHERE id = ?",
            (admin["id"],),
        )
        connection.commit()
    finally:
        connection.close()

    token = create_access_token(user_id=admin["id"])

    response = client.post(
        "/api/admin/events",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "code": "TECH2027",
            "name": "Tech Conference",
            "venue": "Indore Convention Center",
            "category": "Technology",
            "event_date": "2027-05-20",
            "event_time": "10:00",
            "ticket_price": 500,
            "total_seats": 100,
        },
    )

    assert response.status_code == 201

    event = response.json()
    assert event["code"] == "TECH2027"
    assert event["name"] == "Tech Conference"
    assert event["available_seats"] == 100


def test_regular_user_cannot_create_event(client):
    register_user(
        name="Regular User",
        email="user@example.com",
        password="password123",
    )

    user = get_user_by_email("user@example.com")
    token = create_access_token(str(user["id"]))

    response = client.post(
        "/api/admin/events",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "code": "TECH2028",
            "name": "Tech Conference",
            "venue": "Indore",
            "category": "Technology",
            "event_date": "2027-05-20",
            "event_time": "10:00",
            "ticket_price": 500,
            "total_seats": 100,
        },
    )

    assert response.status_code == 403


def test_duplicate_event_code_returns_conflict(client):
    admin = register_user(
        name="Event Admin",
        email="duplicate_admin@example.com",
        password="adminpassword123",
    )

    connection = get_connection()
    try:
        connection.execute(
            "UPDATE users SET role = 'admin' WHERE id = ?",
            (admin["id"],),
        )
        connection.commit()
    finally:
        connection.close()

    token = create_access_token(user_id=admin["id"])

    event_data = {
        "code": "UNIQUE2027",
        "name": "Tech Conference",
        "venue": "Indore",
        "category": "Technology",
        "event_date": "2027-05-20",
        "event_time": "10:00",
        "ticket_price": 500,
        "total_seats": 100,
    }

    headers = {"Authorization": f"Bearer {token}"}

    first_response = client.post(
        "/api/admin/events",
        headers=headers,
        json=event_data,
    )

    second_response = client.post(
        "/api/admin/events",
        headers=headers,
        json=event_data,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_event_with_negative_ticket_price_is_rejected(client):
    admin = register_user(
        name="Validation Admin",
        email="validation_admin@example.com",
        password="adminpassword123",
    )

    connection = get_connection()
    try:
        connection.execute(
            "UPDATE users SET role = 'admin' WHERE id = ?",
            (admin["id"],),
        )
        connection.commit()
    finally:
        connection.close()

    token = create_access_token(user_id=admin["id"])

    response = client.post(
        "/api/admin/events",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "code": "INVALID2027",
            "name": "Invalid Event",
            "venue": "Indore",
            "category": "Technology",
            "event_date": "2027-05-20",
            "event_time": "10:00",
            "ticket_price": -100,
            "total_seats": 100,
        },
    )

    assert response.status_code == 422