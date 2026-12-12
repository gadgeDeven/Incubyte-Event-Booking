# Assessment demo accounts only. Do not use these credentials for real accounts.
from app.database.database import get_connection
from app.auth.password import hash_password

demo_users = [
    ("Rahul Sharma", "rahul.demo@gmail.com", "Rahul@12345"),
    ("Priya Verma", "priya.demo@gmail.com", "Priya@12345"),
    ("Amit Patel", "amit.demo@gmail.com", "Amit@12345"),
]

conn = get_connection()

created = 0
skipped = 0

for name, email, password in demo_users:
    result = conn.execute(
        """
        INSERT OR IGNORE INTO users (
            name,
            email,
            password_hash,
            role
        )
        VALUES (?, ?, ?, 'user')
        """,
        (name, email, hash_password(password)),
    )

    if result.rowcount == 1:
        print("Created user:", name, "|", email)
        created += 1
    else:
        print("Skipped (already exists):", email)
        skipped += 1

conn.commit()

print("\nDemo users setup completed!")
print("Created:", created)
print("Skipped:", skipped)

conn.close()
