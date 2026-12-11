
from datetime import datetime

from app.database.database import get_connection


class EventNotFoundError(Exception):
    pass


class PastEventError(Exception):
    pass


class InsufficientSeatsError(Exception):
    pass


class BookingNotFoundError(Exception):
    pass


class BookingOwnershipError(Exception):
    pass


class BookingAlreadyCancelledError(Exception):
    pass


class BookingCancellationNotAllowedError(Exception):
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


def get_user_bookings(user_id: int):
    connection = get_connection()

    try:
        bookings = connection.execute(
            """
            SELECT
                b.id,
                b.user_id,
                b.event_id,
                b.tickets,
                b.ticket_price,
                b.total_amount,
                b.booking_time,
                b.status,
                e.code AS event_code,
                e.name AS event_name,
                e.venue AS event_venue,
                e.category AS event_category,
                e.event_date,
                e.event_time
            FROM bookings b
            JOIN events e ON b.event_id = e.id
            WHERE b.user_id = ?
            ORDER BY b.booking_time DESC
            """,
            (user_id,),
        ).fetchall()

        return [dict(booking) for booking in bookings]

    finally:
        connection.close()


def cancel_booking(user_id: int, booking_id: int):
    connection = get_connection()

    try:
        booking = connection.execute(
            """
            SELECT
                b.id,
                b.user_id,
                b.event_id,
                b.tickets,
                b.status,
                e.event_date,
                e.event_time
            FROM bookings b
            JOIN events e ON b.event_id = e.id
            WHERE b.id = ?
            """,
            (booking_id,),
        ).fetchone()

        if booking is None:
            raise BookingNotFoundError("Booking not found")

        if booking["user_id"] != user_id:
            raise BookingOwnershipError(
                "You cannot cancel another user's booking"
            )

        if booking["status"] == "cancelled":
            raise BookingAlreadyCancelledError(
                "Booking is already cancelled"
            )

        event_datetime = datetime.fromisoformat(
            f"{booking['event_date']}T{booking['event_time']}"
        )

        if event_datetime <= datetime.now():
            raise BookingCancellationNotAllowedError(
                "Bookings cannot be cancelled after the event starts"
            )

        cursor = connection.execute(
            """
            UPDATE bookings
            SET status = 'cancelled'
            WHERE id = ?
              AND user_id = ?
              AND status = 'confirmed'
            """,
            (booking_id, user_id),
        )

        if cursor.rowcount == 0:
            raise BookingAlreadyCancelledError(
                "Booking is already cancelled"
            )

        connection.execute(
            """
            UPDATE events
            SET available_seats = available_seats + ?
            WHERE id = ?
            """,
            (booking["tickets"], booking["event_id"]),
        )

        connection.commit()

        updated_booking = connection.execute(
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

        return dict(updated_booking)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
