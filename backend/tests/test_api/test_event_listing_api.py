
from datetime import date, timedelta

from app.database.database import get_connection
from app.auth.token import create_access_token
from app.services.auth_service import register_user, get_user_by_email


def create_test_event(
    code="TECH2027",
    name="Tech Conference",
    category="Technology",
    days_from_today=30,
):
    event_date = date.today() + timedelta(days=days_from_today)

    connection = get_connection()
    try:
        connection.execute(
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
                category,
                event_date.isoformat(),
                "10:00",
                500,
                100,
                100,
            ),
        )
        connection.commit()
    finally:
        connection.close()


def create_user_token():
    register_user(
        name="Test User",
        email="listing@example.com",
        password="password123",
    )

    user = get_user_by_email("listing@example.com")
    return create_access_token(user_id=user["id"])


def test_logged_in_user_can_list_upcoming_events(client):
    create_test_event()
    token = create_user_token()

    response = client.get(
        "/api/events",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["code"] == "TECH2027"


def test_event_listing_requires_login(client):
    response = client.get("/api/events")

    assert response.status_code == 401


def test_event_listing_excludes_past_events(client):
    create_test_event(
        code="PAST2025",
        name="Past Conference",
        days_from_today=-30,
    )
    create_test_event(
        code="FUTURE2027",
        name="Future Conference",
        days_from_today=30,
    )

    token = create_user_token()

    response = client.get(
        "/api/events",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    event_codes = [event["code"] for event in response.json()]

    assert "FUTURE2027" in event_codes
    assert "PAST2025" not in event_codes


def test_user_can_search_events_by_name(client):
    create_test_event(
        code="JAVA2027",
        name="Java Developer Conference",
    )
    create_test_event(
        code="AI2027",
        name="Artificial Intelligence Summit",
        category="AI",
    )

    token = create_user_token()

    response = client.get(
        "/api/events?search=Java",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["code"] == "JAVA2027"


def test_user_can_filter_events_by_category(client):
    create_test_event(
        code="TECH2027",
        name="Tech Conference",
        category="Technology",
    )
    create_test_event(
        code="AI2027",
        name="AI Summit",
        category="AI",
    )

    token = create_user_token()

    response = client.get(
        "/api/events?category=AI",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["category"] == "AI"
