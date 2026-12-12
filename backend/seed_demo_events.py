
from app.database.database import get_connection

demo_events = [
    (
        "EVT-TECH-2027",
        "AI & Tech Summit 2027",
        "Indore Convention Centre",
        "Technology",
        "2027-02-20",
        "10:00",
        799,
        100,
        100,
    ),
    (
        "EVT-JAVA-2027",
        "Java Developer Meetup",
        "DAVV Indore",
        "Workshop",
        "2027-03-15",
        "11:00",
        299,
        50,
        50,
    ),
    (
        "EVT-STARTUP-2027",
        "Startup Innovation Fest",
        "Brilliant Convention Centre",
        "Business",
        "2027-04-10",
        "09:30",
        999,
        150,
        150,
    ),
    (
        "EVT-MUSIC-2027",
        "Music Night 2027",
        "Phoenix Citadel Indore",
        "Entertainment",
        "2027-04-25",
        "18:30",
        499,
        200,
        0,
    ),
    (
        "EVT-CYBER-2027",
        "Cyber Security Workshop",
        "SCSIT DAVV Indore",
        "Technology",
        "2027-05-15",
        "10:00",
        399,
        60,
        8,
    ),
    (
        "EVT-AI-BOOTCAMP",
        "AI & Python Bootcamp",
        "Prestige Institute Indore",
        "Workshop",
        "2027-06-10",
        "09:00",
        599,
        40,
        3,
    ),
    (
        "EVT-CLOUD-2027",
        "Cloud Computing Conference",
        "Radisson Blu Indore",
        "Technology",
        "2027-07-20",
        "10:30",
        1299,
        120,
        120,
    ),
    (
        "EVT-CAREER-2027",
        "IT Career & Placement Fair",
        "IIM Indore",
        "Business",
        "2027-08-15",
        "09:30",
        199,
        300,
        275,
    ),
    (
        "EVT-PAST-001",
        "Web Development Bootcamp",
        "SCSIT DAVV Indore",
        "Workshop",
        "2026-11-20",
        "10:00",
        299,
        50,
        20,
    ),
    (
        "EVT-PAST-002",
        "Indore Startup Meetup",
        "Brilliant Convention Centre",
        "Business",
        "2026-12-01",
        "17:00",
        499,
        80,
        0,
    ),
]

conn = get_connection()

created = 0
skipped = 0

for event in demo_events:
    result = conn.execute(
        """
        INSERT OR IGNORE INTO events (
            code,
            name,
            venue,
            category,
            event_date,
            event_time,
            ticket_price,
            total_seats,
            available_seats
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        event,
    )

    if result.rowcount == 1:
        print("Created:", event[1])
        created += 1
    else:
        print("Skipped (already exists):", event[1])
        skipped += 1

conn.commit()

total = conn.execute(
    "SELECT COUNT(*) FROM events"
).fetchone()[0]

conn.close()

print("\nDemo seeding completed!")
print("Created:", created)
print("Skipped:", skipped)
print("Total events in database:", total)
