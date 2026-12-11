from app.database.database import get_connection
from app.auth.password import hash_password

def register_user(name, email, password):
    password_hash = hash_password(password)

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (name, email, password_hash),
        )

        connection.commit()

        return {
            "id": cursor.lastrowid,
            "name": name,
            "email": email,
        }
    finally:
        connection.close()




def get_user_by_email(email):
    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT id, name, email, password_hash, role
            FROM users
            WHERE email = ?
            """,
            (email,),
        ).fetchone()

        return user
    finally:
        connection.close()
