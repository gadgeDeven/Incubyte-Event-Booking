# Incubyte Event Booking System

A web application project for the Incubyte Event Ticket Booking System assessment.

## Tech Stack

### Frontend
- React
- Vite
- Tailwind CSS

### Backend
- Python
- FastAPI
- SQLite

## Project Structure

Incubyte-Event-Booking/
|-- backend/
|   |-- database/
|   |   `-- database.py
|   |-- tests/
|   |   |-- test_database.py
|   |   `-- test_main.py
|   |-- main.py
|   `-- requirements.txt
|-- frontend/
|   |-- src/
|   |   |-- App.jsx
|   |   |-- index.css
|   |   `-- main.jsx
|   |-- index.html
|   `-- package.json
`-- .gitignore

## Current Setup

- React frontend initialized using Vite.
- FastAPI backend initialized.
- SQLite database connection configured.
- Backend health endpoint available at `/`.
- Frontend includes a backend connection check.
- Basic backend tests are passing.

## Run the Project

### Backend

Open a terminal in the `backend` directory:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Backend runs at:

`http://127.0.0.1:8000`

### Frontend

Open another terminal in the `frontend` directory:

```powershell
npm.cmd run dev
```

Frontend runs at the local URL shown by Vite in the terminal.

## Run Backend Tests

From the `backend` directory:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Project Status

Initial project setup and basic frontend-backend connectivity verification are complete. Event booking features are to be implemented as the project progresses.
