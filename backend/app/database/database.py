
from pathlib import Path
import sqlite3

DATABASE_DIR = Path(__file__).resolve().parents[2] / "database"
DATABASE_PATH = DATABASE_DIR / "events.db"

def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection

def initialize_database():
    connection = get_connection()

    try:

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user'
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                venue TEXT NOT NULL,
                category TEXT NOT NULL,
                event_date TEXT NOT NULL,
                event_time TEXT NOT NULL,
                ticket_price REAL NOT NULL CHECK(ticket_price >= 0),
                total_seats INTEGER NOT NULL CHECK(total_seats >= 1),
                available_seats INTEGER NOT NULL
                    CHECK(
                        available_seats >= 0
                        AND available_seats <= total_seats
                    )
            )
            """
        )

        connection.commit()
    finally:
        connection.close()
        