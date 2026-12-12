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


class EventNotFoundError(Exception):
    pass


class EventSeatLimitError(Exception):
    pass


def update_event(event_id: int, event_data: dict) -> dict:
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT total_seats, available_seats
            FROM events
            WHERE id = ?
            """,
            (event_id,),
        )

        existing_event = cursor.fetchone()

        if existing_event is None:
            raise EventNotFoundError()

        booked_seats = (
            existing_event["total_seats"]
            - existing_event["available_seats"]
        )

        new_total_seats = event_data["total_seats"]

        if new_total_seats < booked_seats:
            raise EventSeatLimitError()

        new_available_seats = new_total_seats - booked_seats

        cursor.execute(
            """
            UPDATE events
            SET
                code = ?,
                name = ?,
                venue = ?,
                category = ?,
                event_date = ?,
                event_time = ?,
                ticket_price = ?,
                total_seats = ?,
                available_seats = ?
            WHERE id = ?
            """,
            (
                event_data["code"],
                event_data["name"],
                event_data["venue"],
                event_data["category"],
                event_data["event_date"],
                event_data["event_time"],
                event_data["ticket_price"],
                new_total_seats,
                new_available_seats,
                event_id,
            ),
        )

        connection.commit()

        return {
            "id": event_id,
            **event_data,
            "available_seats": new_available_seats,
        }

    except sqlite3.IntegrityError:
        connection.rollback()
        raise

    except (EventNotFoundError, EventSeatLimitError):
        connection.rollback()
        raise

    finally:
        connection.close()



class EventHasBookingsError(Exception):
    pass


def delete_event(event_id: int) -> None:
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM events WHERE id = ?",
            (event_id,),
        )

        event = cursor.fetchone()

        if event is None:
            raise EventNotFoundError()

        cursor.execute(
            "SELECT id FROM bookings WHERE event_id = ? LIMIT 1",
            (event_id,),
        )

        booking = cursor.fetchone()

        if booking is not None:
            raise EventHasBookingsError()

        cursor.execute(
            "DELETE FROM events WHERE id = ?",
            (event_id,),
        )

        connection.commit()

    except (EventNotFoundError, EventHasBookingsError):
        connection.rollback()
        raise

    except sqlite3.IntegrityError:
        connection.rollback()
        raise

    finally:
        connection.close()



def add_event_seats(event_id: int, seats: int) -> dict:
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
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
            WHERE id = ?
            """,
            (event_id,),
        )

        event = cursor.fetchone()

        if event is None:
            raise EventNotFoundError()

        new_total_seats = event["total_seats"] + seats
        new_available_seats = event["available_seats"] + seats

        cursor.execute(
            """
            UPDATE events
            SET total_seats = ?, available_seats = ?
            WHERE id = ?
            """,
            (new_total_seats, new_available_seats, event_id),
        )

        connection.commit()

        updated_event = dict(event)
        updated_event["total_seats"] = new_total_seats
        updated_event["available_seats"] = new_available_seats

        return updated_event

    except EventNotFoundError:
        connection.rollback()
        raise

    finally:
        connection.close()

