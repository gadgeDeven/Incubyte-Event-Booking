from app.database.database import get_connection, initialize_database


def test_users_table_exists():
    initialize_database()
    connection = get_connection()

    try:
        result = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'users'
            """
        ).fetchone()

        assert result is not None
    finally:
        connection.close()
