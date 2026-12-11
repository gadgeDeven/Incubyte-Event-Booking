
import pytest
from app.database.database import get_connection, initialize_database


def test_events_table_exists_with_required_columns(tmp_path, monkeypatch):
    from app.database import database as database_module

    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        tmp_path / "test_events.db",
    )

    initialize_database()
    connection = get_connection()

    try:
        result = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'events'
            """
        ).fetchone()

        assert result is not None

        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(events)"
            ).fetchall()
        }

        required_columns = {
            "id",
            "code",
            "name",
            "venue",
            "category",
            "event_date",
            "event_time",
            "ticket_price",
            "total_seats",
            "available_seats",
        }

        assert required_columns.issubset(columns)

    finally:
        connection.close()


def test_events_table_rejects_duplicate_event_code(tmp_path, monkeypatch):
    import sqlite3

    from app.database import database as database_module

    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        tmp_path / "test_events.db",
    )

    initialize_database()
    connection = get_connection()

    event_data = (
        "TECH101",
        "Python Conference",
        "DAVV Auditorium",
        "Technology",
        "2027-01-15",
        "10:00",
        500.0,
        100,
        100,
    )

    try:
        connection.execute(
            """
            INSERT INTO events (
                code, name, venue, category, event_date,
                event_time, ticket_price, total_seats,
                available_seats
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            event_data,
        )

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO events (
                    code, name, venue, category, event_date,
                    event_time, ticket_price, total_seats,
                    available_seats
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                event_data,
            )

    finally:
        connection.close()


@pytest.mark.parametrize("available_seats", [101, -1])
def test_events_table_rejects_invalid_available_seats(
    tmp_path,
    monkeypatch,
    available_seats,
):
    import sqlite3

    from app.database import database as database_module

    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        tmp_path / "test_events.db",
    )

    initialize_database()
    connection = get_connection()

    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO events (
                    code, name, venue, category, event_date,
                    event_time, ticket_price, total_seats,
                    available_seats
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "TECH102",
                    "Java Meetup",
                    "DAVV Auditorium",
                    "Technology",
                    "2027-01-20",
                    "11:00",
                    250.0,
                    100,
                    available_seats,
                ),
            )

    finally:
        connection.close()


@pytest.mark.parametrize(
    ("ticket_price", "total_seats"),
    [
        (-1.0, 100),
        (500.0, 0),
    ],
)
def test_events_table_rejects_invalid_price_and_total_seats(
    tmp_path,
    monkeypatch,
    ticket_price,
    total_seats,
):
    import sqlite3

    from app.database import database as database_module

    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        tmp_path / "test_events.db",
    )

    initialize_database()
    connection = get_connection()

    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO events (
                    code, name, venue, category, event_date,
                    event_time, ticket_price, total_seats,
                    available_seats
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "TECH103",
                    "Database Meetup",
                    "DAVV Auditorium",
                    "Technology",
                    "2027-01-20",
                    "11:00",
                    ticket_price,
                    total_seats,
                    100 if total_seats > 0 else 0,
                ),
            )

    finally:
        connection.close()