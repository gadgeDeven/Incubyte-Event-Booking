def test_bookings_table_exists_with_required_columns():
    from app.database.database import get_connection, initialize_database

    initialize_database()

    connection = get_connection()

    try:
        cursor = connection.execute("PRAGMA table_info(bookings)")
        columns = [row["name"] for row in cursor.fetchall()]

        assert "id" in columns
        assert "user_id" in columns
        assert "event_id" in columns
        assert "tickets" in columns
        assert "ticket_price" in columns
        assert "total_amount" in columns
        assert "booking_time" in columns
        assert "status" in columns
    finally:
        connection.close()