from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from app.auth.token import create_access_token
import sqlite3
import re

from app.services.auth_service import register_user, get_user_by_email
from app.auth.password import verify_password
from app.api.dependencies import require_admin, get_current_user
from app.schemas.event import CreateEventRequest, AddSeatsRequest
from app.services.event_service import (
    create_event,
    list_upcoming_events,
    update_event,
    delete_event,
    add_event_seats,
    EventNotFoundError,
    EventSeatLimitError,
    EventHasBookingsError,
)
from app.schemas.booking import CreateBookingRequest
from app.services.booking_service import (
    create_booking,
    EventNotFoundError as BookingEventNotFoundError,
    PastEventError,
    InsufficientSeatsError,
    get_user_bookings,
    cancel_booking,
    BookingNotFoundError,
    BookingOwnershipError,
    BookingAlreadyCancelledError,
    BookingCancellationNotAllowedError,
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
        "name": user["name"],
        "role": user["role"],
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

@app.put("/api/admin/events/{event_id}")
def admin_update_event(
    event_id: int,
    event: CreateEventRequest,
    admin: dict = Depends(require_admin),
):
    try:
        event_data = event.model_dump(mode="json")
        return update_event(event_id, event_data)


    except EventSeatLimitError:
        raise HTTPException(
            status_code=409,
            detail="Total seats cannot be less than already booked seats",
        )

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Event code already exists",
        )
    except EventNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )



@app.delete("/api/admin/events/{event_id}", status_code=204)
def admin_delete_event(
    event_id: int,
    admin: dict = Depends(require_admin),
):
    try:
        delete_event(event_id)

    except EventHasBookingsError:
        raise HTTPException(
            status_code=409,
            detail="Events with booking history cannot be deleted",
        )

    except EventNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )



@app.post("/api/admin/events/{event_id}/seats")
def admin_add_event_seats(
    event_id: int,
    request: AddSeatsRequest,
    admin: dict = Depends(require_admin),
):
    try:
        return add_event_seats(
            event_id=event_id,
            seats=request.seats,
        )

    except EventNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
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
    except BookingEventNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )


@app.get("/api/bookings/my")
def my_bookings(
    current_user: dict = Depends(get_current_user),
):
    return get_user_bookings(
        user_id=current_user["id"],
    )

@app.delete("/api/bookings/{booking_id}")
def cancel_user_booking(
    booking_id: int,
    current_user: dict = Depends(get_current_user),
):
    try:
        return cancel_booking(
            user_id=current_user["id"],
            booking_id=booking_id,
        )

    except BookingNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Booking not found",
        )

    except BookingOwnershipError:
        raise HTTPException(
            status_code=403,
            detail="You cannot cancel another user's booking",
        )

    except BookingAlreadyCancelledError:
        raise HTTPException(
            status_code=409,
            detail="Booking is already cancelled",
        )

    except BookingCancellationNotAllowedError:
        raise HTTPException(
            status_code=409,
            detail="Bookings cannot be cancelled after the event starts",
        )