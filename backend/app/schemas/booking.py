from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator

from app.core.datetime_utils import ensure_utc


class BookTicketsRequest(BaseModel):
    """Payload for booking tickets for an event."""

    tickets: StrictInt = Field(..., ge=1)


class AddSeatsRequest(BaseModel):
    """Payload for adding seats to an existing event."""

    seats: StrictInt = Field(..., ge=1)


class BookingEventSummary(BaseModel):
    """Embedded event details returned with a user's booking."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: float

    @field_validator("date_time")
    @classmethod
    def ensure_utc_date(cls, value: datetime) -> datetime:
        return ensure_utc(value)


class BookingResponse(BaseModel):
    """Public representation of a ticket booking record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    event: BookingEventSummary

    @field_validator("booked_at")
    @classmethod
    def ensure_utc_booked_at(cls, value: datetime) -> datetime:
        return ensure_utc(value)
