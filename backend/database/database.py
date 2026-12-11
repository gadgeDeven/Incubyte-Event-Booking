
from pathlib import Path
import sqlite3

DATABASE_DIR = Path(__file__).parent
DATABASE_PATH = DATABASE_DIR / "events.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection
