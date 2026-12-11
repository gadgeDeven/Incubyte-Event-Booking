import sqlite3

from app.database.database import get_connection


def create_event(event_data: dict) -> dict:
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO events (
                code,
                name,
                venue,
                category,
                event_date,
                event_time,
                ticket_price,
                total_seats,
                available_seats
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event_data["code"],
                event_data["name"],
                event_data["venue"],
                event_data["category"],
                event_data["event_date"],
                event_data["event_time"],
                event_data["ticket_price"],
                event_data["total_seats"],
                event_data["total_seats"],
            ),
        )

        event_id = cursor.lastrowid
        connection.commit()

        return {
            "id": event_id,
            **event_data,
            "available_seats": event_data["total_seats"],
        }

    except sqlite3.IntegrityError:
        connection.rollback()
        raise

    finally:
        connection.close()



from datetime import date


def list_upcoming_events(
    search: str | None = None,
    category: str | None = None,
) -> list[dict]:
    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT
                id,
                code,
                name,
                venue,
                category,
                event_date,
                event_time,
                ticket_price,
                total_seats,
                available_seats
            FROM events
            WHERE event_date >= ?
        """

        parameters = [date.today().isoformat()]

        if search:
            query += " AND LOWER(name) LIKE LOWER(?)"
            parameters.append(f"%{search}%")

        if category:
            query += " AND LOWER(category) = LOWER(?)"
            parameters.append(category)

        query += " ORDER BY event_date ASC, event_time ASC"

        cursor.execute(query, parameters)
        events = cursor.fetchall()

        return [dict(event) for event in events]

    finally:
        connection.close()
