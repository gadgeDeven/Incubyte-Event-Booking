from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from app.auth.token import create_access_token
import sqlite3
import re

from app.services.auth_service import register_user, get_user_by_email
from app.auth.password import verify_password
from app.api.dependencies import require_admin, get_current_user
from app.schemas.event import CreateEventRequest
from app.services.event_service import create_event, list_upcoming_events
from app.schemas.booking import CreateBookingRequest
from app.services.booking_service import (
    create_booking,
    EventNotFoundError,
    PastEventError,
    InsufficientSeatsError,
)
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2)
    email: str
    password: str = Field(min_length=8)

    @field_validator("email")
    @classmethod
    def validate_email(cls, email):
        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
            raise ValueError("Invalid email format")
        return email

class LoginRequest(BaseModel):
    email: str
    password: str


@app.get("/")
def home():
    return {
        "message": "Incubyte Event Booking Backend is working!"
    }


@app.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
def register(request: RegisterRequest):
    try:
        user = register_user(
            name=request.name,
            email=request.email,
            password=request.password,
        )

        return user

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        )


@app.post("/api/auth/login")
def login(request: LoginRequest):
    user = get_user_by_email(request.email)

    if user is None or not verify_password(
        request.password,
        user["password_hash"],
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )




    access_token = create_access_token(user_id=user["id"])

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }

@app.post("/api/admin/events", status_code=201)
def admin_create_event(
    event: CreateEventRequest,
    admin: dict = Depends(require_admin),
):
    try:
        event_data = event.model_dump(mode="json")
        return create_event(event_data)

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Event code already exists",
        )



@app.get("/api/events")
def get_events(
    search: str | None = None,
    category: str | None = None,
    current_user: dict = Depends(get_current_user),
):
    return list_upcoming_events(
        search=search,
        category=category,
    )


@app.post("/api/events/{event_id}/bookings", status_code=201)
def book_event(
    event_id: int,
    booking_data: CreateBookingRequest,
    current_user=Depends(get_current_user),
):
    try:
        return create_booking(
            user_id=current_user["id"],
            event_id=event_id,
            tickets=booking_data.tickets,
        )

    except EventNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    except PastEventError:
        raise HTTPException(
            status_code=409,
            detail="Past events cannot be booked",
        )

    except InsufficientSeatsError:
        raise HTTPException(
            status_code=409,
            detail="Not enough seats available",
        )
