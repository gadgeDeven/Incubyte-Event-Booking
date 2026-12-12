from datetime import date, time
from pydantic import BaseModel, Field


class CreateEventRequest(BaseModel):
    code: str = Field(min_length=2)
    name: str = Field(min_length=2)
    venue: str = Field(min_length=2)
    category: str = Field(min_length=2)
    event_date: date
    event_time: time
    ticket_price: float = Field(ge=0)
    total_seats: int = Field(ge=1)



class AddSeatsRequest(BaseModel):
    seats: int = Field(gt=0)
