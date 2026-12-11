
from datetime import date, timedelta
from uuid import uuid4

from app.database.database import get_connection
from app.auth.token import create_access_token
from app.services.auth_service import register_user, get_user_by_email


def create_test_event(
    code="BOOK2027",
    name="Booking Test Event",
    days_from_today=30,
    total_seats=10,
):
    event_date = date.today() + timedelta(days=days_from_today)

    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO events (
                code, name, venue, category, event_date, event_time,
                ticket_price, total_seats, available_seats
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                code,
                name,
                "Indore Convention Center",
                "Technology",
                event_date.isoformat(),
                "10:00",
                500,
                total_seats,
                total_seats,
            ),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def create_user_token():
    email = f"booking-{uuid4().hex}@example.com"

    register_user(
        name="Booking User",
        email=email,
        password="password123",
    )

    user = get_user_by_email(email)
    return create_access_token(user_id=user["id"])

def get_available_seats(event_id):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT available_seats FROM events WHERE id = ?",
            (event_id,),
        ).fetchone()

        return row["available_seats"]
    finally:
        connection.close()


def test_logged_in_user_can_book_tickets(client):
    event_id = create_test_event()
    token = create_user_token()

    response = client.post(
        f"/api/events/{event_id}/bookings",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201
    assert response.json()["event_id"] == event_id
    assert response.json()["tickets"] == 2
    assert response.json()["status"] == "confirmed"
    assert get_available_seats(event_id) == 8


def test_booking_requires_login(client):
    event_id = create_test_event()

    response = client.post(
        f"/api/events/{event_id}/bookings",
        json={"tickets": 2},
    )

    assert response.status_code == 401
    assert get_available_seats(event_id) == 10


def test_booking_more_than_available_seats_is_rejected(client):
    event_id = create_test_event(total_seats=5)
    token = create_user_token()

    response = client.post(
        f"/api/events/{event_id}/bookings",
        json={"tickets": 6},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 409
    assert get_available_seats(event_id) == 5


def test_booking_zero_tickets_is_rejected(client):
    event_id = create_test_event()
    token = create_user_token()

    response = client.post(
        f"/api/events/{event_id}/bookings",
        json={"tickets": 0},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422
    assert get_available_seats(event_id) == 10


def test_past_event_cannot_be_booked(client):
    event_id = create_test_event(days_from_today=-10)
    token = create_user_token()

    response = client.post(
        f"/api/events/{event_id}/bookings",
        json={"tickets": 1},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 409
    assert get_available_seats(event_id) == 10


def test_user_can_view_their_bookings(client):
    event_id = create_test_event()
    token = create_user_token()

    booking_response = client.post(
        f"/api/events/{event_id}/bookings",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert booking_response.status_code == 201

    response = client.get(
        "/api/bookings/my",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["tickets"] == 2


def test_user_can_cancel_their_booking(client):
    event_id = create_test_event()
    token = create_user_token()

    booking_response = client.post(
        f"/api/events/{event_id}/bookings",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {token}"},
    )

    booking_id = booking_response.json()["id"]

    response = client.delete(
        f"/api/bookings/{booking_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_booking_cancellation_requires_login(client):
    response = client.delete("/api/bookings/1")

    assert response.status_code == 401

def test_cancelling_booking_restores_available_seats(client):
    from app.database.database import get_connection

    event_id = create_test_event()
    token = create_user_token()

    connection = get_connection()
    initial_seats = connection.execute(
        "SELECT available_seats FROM events WHERE id = ?",
        (event_id,),
    ).fetchone()["available_seats"]
    connection.close()

    booking_response = client.post(
        f"/api/events/{event_id}/bookings",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert booking_response.status_code == 201

    booking_id = booking_response.json()["id"]

    cancel_response = client.delete(
        f"/api/bookings/{booking_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert cancel_response.status_code == 200

    connection = get_connection()
    final_seats = connection.execute(
        "SELECT available_seats FROM events WHERE id = ?",
        (event_id,),
    ).fetchone()["available_seats"]
    connection.close()

    assert final_seats == initial_seats


def test_cancelled_booking_cannot_be_cancelled_again(client):
    event_id = create_test_event()
    token = create_user_token()

    booking_response = client.post(
        f"/api/events/{event_id}/bookings",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {token}"},
    )

    booking_id = booking_response.json()["id"]
    headers = {"Authorization": f"Bearer {token}"}

    first_cancel = client.delete(
        f"/api/bookings/{booking_id}",
        headers=headers,
    )

    assert first_cancel.status_code == 200

    second_cancel = client.delete(
        f"/api/bookings/{booking_id}",
        headers=headers,
    )

    assert second_cancel.status_code == 409


def test_user_cannot_cancel_another_users_booking(client):
    event_id = create_test_event()

    user_a_token = create_user_token()
    user_b_token = create_user_token()

    booking_response = client.post(
        f"/api/events/{event_id}/bookings",
        json={"tickets": 1},
        headers={"Authorization": f"Bearer {user_a_token}"},
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    cancel_response = client.delete(
        f"/api/bookings/{booking_id}",
        headers={"Authorization": f"Bearer {user_b_token}"},
    )

    assert cancel_response.status_code == 403