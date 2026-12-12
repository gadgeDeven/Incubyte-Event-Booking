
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


def test_admin_can_update_event(client):
    admin = register_user(
        name="Update Admin",
        email="update_admin@example.com",
        password="adminpassword123",
    )

    connection = get_connection()
    try:
        connection.execute(
            "UPDATE users SET role = 'admin' WHERE id = ?",
            (admin["id"],),
        )
        connection.commit()

        cursor = connection.execute(
            """
            INSERT INTO events (
                code, name, venue, category, event_date, event_time,
                ticket_price, total_seats, available_seats
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "BEFORE2027",
                "Original Tech Event",
                "Indore",
                "Technology",
                "2027-05-20",
                "10:00",
                500,
                100,
                100,
            ),
        )
        connection.commit()
        event_id = cursor.lastrowid
    finally:
        connection.close()

    token = create_access_token(user_id=admin["id"])

    response = client.put(
        f"/api/admin/events/{event_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "code": "UPDATED2027",
            "name": "Updated Tech Conference",
            "venue": "Indore Convention Hall",
            "category": "Technology",
            "event_date": "2027-06-15",
            "event_time": "11:00",
            "ticket_price": 750,
            "total_seats": 150,
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Tech Conference"
    assert response.json()["code"] == "UPDATED2027"
    assert response.json()["total_seats"] == 150


def test_regular_user_cannot_update_event(client):
    user = register_user(
        name="Regular Update User",
        email="regular_update@example.com",
        password="password123",
    )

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
                "USERTEST2027",
                "Original Event",
                "Indore",
                "Technology",
                "2027-05-20",
                "10:00",
                500,
                100,
                100,
            ),
        )
        connection.commit()
        event_id = cursor.lastrowid
    finally:
        connection.close()

    token = create_access_token(user_id=user["id"])

    response = client.put(
        f"/api/admin/events/{event_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "code": "UPDATEDUSER2027",
            "name": "Updated Event",
            "venue": "Indore",
            "category": "Technology",
            "event_date": "2027-06-15",
            "event_time": "11:00",
            "ticket_price": 750,
            "total_seats": 150,
        },
    )

    assert response.status_code == 403


def test_update_nonexistent_event_returns_404(client):
    admin = register_user(
        name="Missing Event Admin",
        email="missing_event_admin@example.com",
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

    response = client.put(
        "/api/admin/events/99999",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "code": "MISSING2027",
            "name": "Missing Event",
            "venue": "Indore",
            "category": "Technology",
            "event_date": "2027-06-15",
            "event_time": "11:00",
            "ticket_price": 750,
            "total_seats": 150,
        },
    )

    assert response.status_code == 404


def test_update_event_with_duplicate_code_returns_409(client):
    admin = register_user(
        name="Duplicate Update Admin",
        email="duplicate_update_admin@example.com",
        password="adminpassword123",
    )

    connection = get_connection()
    try:
        connection.execute(
            "UPDATE users SET role = 'admin' WHERE id = ?",
            (admin["id"],),
        )

        cursor = connection.execute(
            """
            INSERT INTO events (
                code, name, venue, category, event_date, event_time,
                ticket_price, total_seats, available_seats
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "UPDATE_TARGET2027",
                "Target Event",
                "Indore",
                "Technology",
                "2027-05-20",
                "10:00",
                500,
                100,
                100,
            ),
        )
        connection.commit()
        event_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO events (
                code, name, venue, category, event_date, event_time,
                ticket_price, total_seats, available_seats
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "UPDATE_TAKEN2027",
                "Existing Event",
                "Indore",
                "Technology",
                "2027-05-21",
                "10:00",
                500,
                100,
                100,
            ),
        )
        connection.commit()
    finally:
        connection.close()

    token = create_access_token(user_id=admin["id"])

    response = client.put(
        f"/api/admin/events/{event_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "code": "UPDATE_TAKEN2027",
            "name": "Updated Target Event",
            "venue": "Indore",
            "category": "Technology",
            "event_date": "2027-06-15",
            "event_time": "11:00",
            "ticket_price": 750,
            "total_seats": 150,
        },
    )

    assert response.status_code == 409


def create_delete_test_admin_and_event():
    admin = register_user(
        name="Delete Admin",
        email="delete_admin@example.com",
        password="adminpassword123",
    )

    connection = get_connection()
    try:
        connection.execute(
            "UPDATE users SET role = 'admin' WHERE id = ?",
            (admin["id"],),
        )

        cursor = connection.execute(
            """
            INSERT INTO events (
                code, name, venue, category, event_date, event_time,
                ticket_price, total_seats, available_seats
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "DELETE2027",
                "Delete Test Event",
                "Indore",
                "Technology",
                "2027-05-20",
                "10:00",
                500,
                100,
                100,
            ),
        )
        connection.commit()
        event_id = cursor.lastrowid
    finally:
        connection.close()

    token = create_access_token(user_id=admin["id"])
    return event_id, {"Authorization": f"Bearer {token}"}


def test_admin_can_delete_event(client):
    event_id, headers = create_delete_test_admin_and_event()

    response = client.delete(
        f"/api/admin/events/{event_id}",
        headers=headers,
    )

    assert response.status_code == 204

    connection = get_connection()
    try:
        event = connection.execute(
            "SELECT id FROM events WHERE id = ?",
            (event_id,),
        ).fetchone()
        assert event is None
    finally:
        connection.close()


def test_regular_user_cannot_delete_event(client):
    event_id, _ = create_delete_test_admin_and_event()

    user = register_user(
        name="Regular Delete User",
        email="regular_delete@example.com",
        password="password123",
    )

    token = create_access_token(user_id=user["id"])

    response = client.delete(
        f"/api/admin/events/{event_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


def test_delete_nonexistent_event_returns_404(client):
    _, headers = create_delete_test_admin_and_event()

    response = client.delete(
        "/api/admin/events/99999",
        headers=headers,
    )

    assert response.status_code == 404


def test_admin_cannot_delete_event_with_bookings(client):
    event_id, headers = create_delete_test_admin_and_event()

    user = register_user(
        name="Booking User",
        email="delete_booking_user@example.com",
        password="password123",
    )

    connection = get_connection()
    try:
        connection.execute(
            """
            INSERT INTO bookings (
                user_id, event_id, tickets, ticket_price,
                total_amount, status
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user["id"],
                event_id,
                2,
                500,
                1000,
                "confirmed",
            ),
        )
        connection.commit()
    finally:
        connection.close()

    response = client.delete(
        f"/api/admin/events/{event_id}",
        headers=headers,
    )

    assert response.status_code == 409



def test_admin_can_add_seats_to_event(client):
    event_id, headers = create_delete_test_admin_and_event()

    response = client.post(
        f"/api/admin/events/{event_id}/seats",
        headers=headers,
        json={"seats": 20},
    )

    assert response.status_code == 200

    connection = get_connection()
    try:
        event = connection.execute(
            "SELECT total_seats, available_seats FROM events WHERE id = ?",
            (event_id,),
        ).fetchone()

        assert event["total_seats"] == 120
        assert event["available_seats"] == 120
    finally:
        connection.close()


def test_regular_user_cannot_add_seats(client):
    event_id, _ = create_delete_test_admin_and_event()

    user = register_user(
        name="Regular Seats User",
        email="regular_seats@example.com",
        password="password123",
    )

    token = create_access_token(user_id=user["id"])

    response = client.post(
        f"/api/admin/events/{event_id}/seats",
        headers={"Authorization": f"Bearer {token}"},
        json={"seats": 20},
    )

    assert response.status_code == 403


def test_add_seats_to_nonexistent_event_returns_404(client):
    _, headers = create_delete_test_admin_and_event()

    response = client.post(
        "/api/admin/events/99999/seats",
        headers=headers,
        json={"seats": 20},
    )

    assert response.status_code == 404


def test_add_zero_seats_is_rejected(client):
    event_id, headers = create_delete_test_admin_and_event()

    response = client.post(
        f"/api/admin/events/{event_id}/seats",
        headers=headers,
        json={"seats": 0},
    )

    assert response.status_code == 422


def test_add_negative_seats_is_rejected(client):
    event_id, headers = create_delete_test_admin_and_event()

    response = client.post(
        f"/api/admin/events/{event_id}/seats",
        headers=headers,
        json={"seats": -5},
    )

    assert response.status_code == 422
