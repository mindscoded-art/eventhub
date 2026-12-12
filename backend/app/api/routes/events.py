from datetime import datetime

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.booking import AddSeatsRequest, BookingResponse, BookTicketsRequest
from app.schemas.event import EventCreate, EventResponse, EventUpdate
from app.services.booking_service import BookingService
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["Events"])


def _get_event_service(db: Session = Depends(get_db)) -> EventService:
    return EventService(EventRepository(db))


def _get_booking_service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(BookingRepository(db), EventRepository(db))


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreate,
    _admin: User = Depends(require_admin),
    service: EventService = Depends(_get_event_service),
) -> EventResponse:
    """Create a new event (Admin only)."""
    event = service.create_event(payload)
    return EventResponse.model_validate(event)


@router.get("", response_model=list[EventResponse])
def list_events(
    include_past: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    service: EventService = Depends(_get_event_service),
) -> list[EventResponse]:
    """List all upcoming events (admins may optionally include past events)."""
    allow_past = include_past and current_user.role == "admin"
    events = service.list_upcoming_events(include_past=allow_past)
    return [EventResponse.model_validate(ev) for ev in events]


@router.get("/search", response_model=list[EventResponse])
def search_events(
    name: str | None = Query(default=None),
    venue: str | None = Query(default=None),
    category: str | None = Query(default=None),
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    min_price: float | None = Query(default=None, ge=0, allow_inf_nan=False),
    max_price: float | None = Query(default=None, ge=0, allow_inf_nan=False),
    include_past: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    service: EventService = Depends(_get_event_service),
) -> list[EventResponse]:
    """Search events by name, venue, category, date range, or price range."""
    allow_past = include_past and current_user.role == "admin"
    events = service.search_events(
        name=name,
        venue=venue,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_price=min_price,
        max_price=max_price,
        include_past=allow_past,
    )
    return [EventResponse.model_validate(ev) for ev in events]


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    payload: EventUpdate,
    _admin: User = Depends(require_admin),
    service: EventService = Depends(_get_event_service),
) -> EventResponse:
    """Update an existing event's details (Admin only)."""
    event = service.update_event(event_id, payload)
    return EventResponse.model_validate(event)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    _admin: User = Depends(require_admin),
    service: EventService = Depends(_get_event_service),
) -> None:
    """Delete an event by ID (Admin only)."""
    service.delete_event(event_id)


@router.post("/{event_id}/book", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def book_event_tickets(
    event_id: int,
    payload: BookTicketsRequest,
    current_user: User = Depends(get_current_user),
    service: BookingService = Depends(_get_booking_service),
) -> BookingResponse:
    """Book tickets for an upcoming event."""
    booking = service.book_tickets(current_user, event_id, payload.tickets)
    return BookingResponse.model_validate(booking)


@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_event_seats(
    event_id: int,
    payload: AddSeatsRequest,
    _admin: User = Depends(require_admin),
    service: BookingService = Depends(_get_booking_service),
) -> EventResponse:
    """Increase available seat capacity for an event (Admin only)."""
    event = service.add_seats(event_id, payload.seats)
    return EventResponse.model_validate(event)
