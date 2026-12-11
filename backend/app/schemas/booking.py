from pydantic import BaseModel, Field


class CreateBookingRequest(BaseModel):
    tickets: int = Field(ge=1)