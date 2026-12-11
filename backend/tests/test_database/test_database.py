
from app.database.database import get_connection, DATABASE_PATH


def test_database_connection():
    connection = get_connection()

    assert connection is not None
    assert DATABASE_PATH.exists()

    foreign_keys = connection.execute(
        "PRAGMA foreign_keys"
    ).fetchone()[0]

    assert foreign_keys == 1

    connection.close()
