from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.datetime_utils import ensure_utc


class EventBase(BaseModel):
    """Shared validation rules for event payloads."""

    event_code: str = Field(..., min_length=2, max_length=50)
    name: str = Field(..., min_length=2, max_length=200)
    venue: str = Field(..., min_length=2, max_length=200)
    category: str = Field(..., min_length=2, max_length=80)
    date_time: datetime
    ticket_price: float = Field(..., ge=0)
    seats_available: int = Field(..., ge=0)

    @field_validator("event_code")
    @classmethod
    def normalize_event_code(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if len(cleaned) < 2:
            raise ValueError("Event code must be at least 2 characters")
        return cleaned

    @field_validator("name", "venue")
    @classmethod
    def strip_text_fields(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Field must contain at least 2 characters")
        return cleaned

    @field_validator("category")
    @classmethod
    def normalize_category(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if len(cleaned) < 2:
            raise ValueError("Category must be at least 2 characters")
        return cleaned

    @field_validator("date_time")
    @classmethod
    def normalize_datetime(cls, value: datetime) -> datetime:
        return ensure_utc(value)


class EventCreate(EventBase):
    """Payload for creating a new event."""


class EventUpdate(BaseModel):
    """Payload for updating an existing event."""

    event_code: str | None = Field(default=None, min_length=2, max_length=50)
    name: str | None = Field(default=None, min_length=2, max_length=200)
    venue: str | None = Field(default=None, min_length=2, max_length=200)
    category: str | None = Field(default=None, min_length=2, max_length=80)
    date_time: datetime | None = None
    ticket_price: float | None = Field(default=None, ge=0)
    seats_available: int | None = Field(default=None, ge=0)

    @field_validator("event_code")
    @classmethod
    def normalize_event_code(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().upper()
        if len(cleaned) < 2:
            raise ValueError("Event code must be at least 2 characters")
        return cleaned

    @field_validator("name", "venue")
    @classmethod
    def strip_text_fields(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Field must contain at least 2 characters")
        return cleaned

    @field_validator("category")
    @classmethod
    def normalize_category(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().lower()
        if len(cleaned) < 2:
            raise ValueError("Category must be at least 2 characters")
        return cleaned

    @field_validator("date_time")
    @classmethod
    def normalize_datetime(cls, value: datetime | None) -> datetime | None:
        return ensure_utc(value) if value is not None else None


class EventResponse(BaseModel):
    """Public representation of an event."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: float
    seats_available: int

    @field_validator("date_time")
    @classmethod
    def ensure_utc_response(cls, value: datetime) -> datetime:
        return ensure_utc(value)
