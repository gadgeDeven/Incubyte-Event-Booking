from datetime import datetime

from app.database.database import get_connection


class EventNotFoundError(Exception):
    pass


class PastEventError(Exception):
    pass


class InsufficientSeatsError(Exception):
    pass


def create_booking(user_id: int, event_id: int, tickets: int):
    connection = get_connection()

    try:
        event = connection.execute(
            """
            SELECT id, event_date, event_time, ticket_price, available_seats
            FROM events
            WHERE id = ?
            """,
            (event_id,),
        ).fetchone()

        if event is None:
            raise EventNotFoundError("Event not found")

        event_datetime = datetime.fromisoformat(
            f"{event['event_date']}T{event['event_time']}"
        )

        if event_datetime <= datetime.now():
            raise PastEventError("Past events cannot be booked")

        cursor = connection.execute(
            """
            UPDATE events
            SET available_seats = available_seats - ?
            WHERE id = ?
              AND available_seats >= ?
            """,
            (tickets, event_id, tickets),
        )

        if cursor.rowcount == 0:
            raise InsufficientSeatsError("Not enough seats available")

        ticket_price = event["ticket_price"]
        total_amount = ticket_price * tickets

        cursor = connection.execute(
            """
            INSERT INTO bookings (
                user_id,
                event_id,
                tickets,
                ticket_price,
                total_amount,
                status
            )
            VALUES (?, ?, ?, ?, ?, 'confirmed')
            """,
            (
                user_id,
                event_id,
                tickets,
                ticket_price,
                total_amount,
            ),
        )

        booking_id = cursor.lastrowid

        connection.commit()

        booking = connection.execute(
            """
            SELECT
                id,
                user_id,
                event_id,
                tickets,
                ticket_price,
                total_amount,
                booking_time,
                status
            FROM bookings
            WHERE id = ?
            """,
            (booking_id,),
        ).fetchone()

        return dict(booking)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()