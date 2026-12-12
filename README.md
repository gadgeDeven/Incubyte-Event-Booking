# Incubyte Event Booking System

A full-stack Event Ticket Booking System developed as part of the Incubyte assessment. Users can discover upcoming events, book tickets, and manage their bookings. Administrators can manage events and ticket availability.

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
- Booking confirmation and digital ticket interface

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
- HTML5
- CSS3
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
│   │   ├── auth/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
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
├── screenshots/
├── prompts/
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

Open a second terminal from the project root:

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

Demo users and credentials are intended only for local testing. Do not use demo passwords in a production environment.

## Run Tests

From the project root with the virtual environment activated:

```cmd
cd backend
python -m pytest tests
```

The tests cover authentication, password hashing, token validation, database constraints, event management, booking operations, authorization, and cancellation behavior.

### Latest Test Results

- Backend: **56 passed**
- Frontend ESLint: **Passed**
- Frontend production build: **Passed**
- Browser verification: Main user booking and admin management workflows manually tested

A Starlette deprecation warning related to the current test client dependency was observed during the backend test run. It did not cause test failures.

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

## Screenshots

### 1. User Registration
![User Registration](screenshots/Screenshot%20(18).png)

### 2. User Login
![User Login](screenshots/Screenshot%20(19).png)

### 3. Admin Login and Event Exploration
![Admin Login and Event Exploration](screenshots/Screenshot%20(20).png)

### 4. Event Listing – Initial View
![Event Listing](screenshots/Screenshot%20(21).png)

### 5. Event Listing – Scrolled View
![Event Listing Scrolled](screenshots/Screenshot%20(22).png)

### 6. Event Listing – Lower Section
![Event Listing Lower Section](screenshots/Screenshot%20(23).png)

### 7. Admin Panel – Event Creation and Management
![Admin Panel](screenshots/Screenshot%20(24).png)

### 8. Admin Panel – Create and Manage Events
![Admin Event Creation and Management](screenshots/Screenshot%20(25).png)

### 9. Admin Panel – Full Dashboard
![Admin Dashboard](screenshots/Screenshot%20(26).png)

### 10. User Explore Events – Search
![Explore Events Search](screenshots/Screenshot%20(27).png)

### 11. User Explore Events – Event Cards
![Explore Events](screenshots/Screenshot%20(28).png)

### 12. My Bookings
![My Bookings](screenshots/Screenshot%20(29).png)

### 13. Booking Confirmation Popup
![Booking Confirmation](screenshots/Screenshot%20(30).png)

### 14. Booking Success
![Booking Success](screenshots/Screenshot%20(31).png)

### 15. My Bookings – New Booking
![My Bookings New Booking](screenshots/Screenshot%20(32).png)

### 16. View Booking Details
![View Booking Details](screenshots/Screenshot%20(33).png)

### 17. Booking Cancellation Confirmation
![Booking Cancellation](screenshots/Screenshot%20(34).png)

### 18. My Bookings – After Cancellation
![My Bookings After Cancellation](screenshots/Screenshot%20(35).png)



## My AI Usage

### AI Tools Used

ChatGPT was used as an AI-assisted development and learning tool during this assessment.

### How AI Was Used

- Discussing application requirements and breaking them into implementation tasks
- Exploring backend API structure, service responsibilities, and validation approaches
- Supporting a test-driven development workflow by discussing tests, expected behavior, and implementation steps
- Debugging errors based on terminal output and test failures
- Reviewing code organization, maintainability, and potential edge cases
- Improving project documentation and preparing the final submission checklist

### My Approach to AI-Assisted Development

AI suggestions were treated as assistance rather than unquestioned solutions. I worked through the implementation steps, ran the backend test suite, checked frontend linting and production builds, and manually verified important user and administrator workflows.

The experience helped me work through implementation and debugging more systematically. It also reinforced that a software developer must understand the requirements, evaluate proposed solutions, verify behavior through tests, and take responsibility for the final code.

## Project Status

The core event booking workflow, user authentication, admin event management, frontend integration, and automated backend tests have been implemented.

The project has undergone automated testing, frontend quality checks, manual workflow verification, and Git version control review.
