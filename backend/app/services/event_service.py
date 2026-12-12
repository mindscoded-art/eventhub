import math
from datetime import datetime

from app.core.datetime_utils import ensure_utc
from app.core.exceptions import AppError, ConflictError, NotFoundError
from app.models.event import Event
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventUpdate


class EventService:
    """Business logic for managing and searching events."""

    def __init__(self, event_repo: EventRepository) -> None:
        self.event_repo = event_repo

    def create_event(self, payload: EventCreate) -> Event:
        existing = self.event_repo.get_by_code(payload.event_code)
        if existing is not None:
            raise ConflictError(f"Event code '{payload.event_code}' already exists")
        return self.event_repo.create(payload.model_dump())

    def list_upcoming_events(self, include_past: bool = False) -> list[Event]:
        return self.event_repo.list_events(include_past=include_past)

    def search_events(
        self,
        *,
        name: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        include_past: bool = False,
    ) -> list[Event]:
        if (min_price is not None and not math.isfinite(min_price)) or (
            max_price is not None and not math.isfinite(max_price)
        ):
            raise AppError("Price filters must be finite numbers", status_code=400)
        if min_price is not None and max_price is not None and min_price > max_price:
            raise AppError("min_price cannot be greater than max_price", status_code=400)
        if (
            start_date is not None
            and end_date is not None
            and ensure_utc(start_date) > ensure_utc(end_date)
        ):
            raise AppError("start_date cannot be later than end_date", status_code=400)

        return self.event_repo.search(
            name=name,
            venue=venue,
            category=category,
            start_date=start_date,
            end_date=end_date,
            min_price=min_price,
            max_price=max_price,
            include_past=include_past,
        )

    def update_event(self, event_id: int, payload: EventUpdate) -> Event:
        event = self.event_repo.get_by_id(event_id)
        if event is None:
            raise NotFoundError(f"Event with id {event_id} not found")

        updates = payload.model_dump(exclude_unset=True)
        if "event_code" in updates and updates["event_code"] is not None:
            existing = self.event_repo.get_by_code(updates["event_code"])
            if existing is not None and existing.id != event.id:
                raise ConflictError(
                    f"Event code '{updates['event_code']}' already exists"
                )

        return self.event_repo.update(event, updates)

    def delete_event(self, event_id: int) -> None:
        event = self.event_repo.get_by_id(event_id)
        if event is None:
            raise NotFoundError(f"Event with id {event_id} not found")
        if self.event_repo.has_bookings(event_id):
            raise ConflictError(
                "Cannot delete event with existing bookings; booking history must be preserved"
            )
        self.event_repo.delete(event)
