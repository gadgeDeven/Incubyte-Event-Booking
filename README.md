# Incubyte Event Booking System

A full-stack event ticket booking web application developed as part of the Incubyte assessment. Users can discover upcoming events, book tickets, and manage their bookings. Administrators can manage events and ticket availability.

## Features

### User Features
- User registration and login
- Secure password hashing and token-based authentication
- Browse upcoming events
- Search events by name
- Filter events by category
- Book one or more tickets
- View personal booking history
- Cancel eligible bookings
- Ticket availability updates after booking and cancellation
- Booking confirmation interface

### Admin Features
- Create new events
- Update event details
- Delete events when booking history permits
- Add seats to existing events
- Admin-only access control
- Prevent reducing seat capacity below existing bookings

### Booking and Validation
- Only upcoming events can be booked
- Ticket quantity must be valid and available
- Prevent overbooking through database transactions
- Store booking price at the time of purchase
- Users can cancel only their own eligible bookings
- Prevent duplicate cancellation
- Restore seats after successful cancellation

## Tech Stack

### Frontend
- React
- Vite
- JavaScript
- CSS
- ESLint

### Backend
- Python
- FastAPI
- SQLite
- Pydantic
- Custom token-based authentication
- PBKDF2-HMAC-SHA256 password hashing

### Testing
- Pytest
- FastAPI TestClient
- HTTPX
- Temporary SQLite databases for isolated tests

## Project Structure

```text
Incubyte-Event-Booking/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── dependencies.py
│   │   ├── auth/
│   │   │   ├── password.py
│   │   │   └── token.py
│   │   ├── database/
│   │   │   └── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   │   ├── booking.py
│   │   │   └── event.py
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── booking_service.py
│   │   │   └── event_service.py
│   │   └── main.py
│   ├── tests/
│   │   ├── test_api/
│   │   ├── test_auth/
│   │   └── test_database/
│   ├── seed_demo_events.py
│   ├── seed_demo_users.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   └── package.json
├── .gitignore
└── README.md
```

## Prerequisites

Install the following before running the project:

- Python 3.12 or later
- Node.js and npm
- Git

## Setup and Run

### 1. Clone the repository

```bash
git clone https://github.com/gadgeDeven/Incubyte-Event-Booking.git
cd Incubyte-Event-Booking
```

### 2. Set up the backend

Create and activate a virtual environment from the project root.

**Windows:**

```cmd
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```cmd
cd backend
pip install -r requirements.txt
```

Start the backend:

```cmd
python -m uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

### 3. Set up the frontend

Open a second terminal:

```cmd
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite, typically:

http://localhost:5173

## Demo Data

Optional seed scripts are available in the backend directory to populate the local database with sample events and demo users.

Run them from the `backend` directory with the virtual environment activated:

```cmd
python seed_demo_events.py
python seed_demo_users.py
```

The event seed script includes a variety of sample records, including sold-out, almost-full, upcoming, and past events.

**Note:** Demo users and credentials are intended only for local testing. Do not use demo passwords in a production environment.

## Run Tests

From the project root with the virtual environment activated:

```cmd
cd backend
python -m pytest tests
```

The tests cover authentication, password hashing, token validation, database constraints, event management, booking operations, authorization, and cancellation behavior.

Latest verified test result: **56 passed, 1 warning.**

## Frontend Quality Checks

From the frontend directory:

```cmd
npm run lint
npm run build
```

Both commands were successfully verified during development.

## API Overview

The backend provides API operations for:

- User registration and login
- Authenticated event listing and filtering
- Event creation, updating, deletion, and seat management for administrators
- Ticket booking
- Viewing personal bookings
- Booking cancellation

For exact endpoint paths, request schemas, response formats, and interactive testing, use the FastAPI Swagger documentation:

http://127.0.0.1:8000/docs

## Security and Data Integrity

- Passwords are stored as salted hashes, not plain text
- Authenticated routes validate access tokens
- Administrator permissions are checked on the backend
- Booking ownership is validated before cancellation
- Database constraints protect important data relationships
- Booking and seat updates use transactional database operations to help prevent overbooking

## Project Status

The core event booking workflow, user authentication, admin event management, frontend integration, and automated backend tests have been implemented.

The project is undergoing final code-quality review, documentation improvement, and submission preparation.
