from datetime import datetime

from app.core.exceptions import ConflictError, NotFoundError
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
        self.event_repo.delete(event)
