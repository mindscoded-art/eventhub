from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.datetime_utils import ensure_utc, utc_now
from app.core.exceptions import ConflictError
from app.models.event import Event


class EventRepository:
    """Data-access layer for Event entities."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, event_id: int) -> Event | None:
        return self.db.get(Event, event_id)

    def get_by_code(self, event_code: str) -> Event | None:
        stmt = select(Event).where(Event.event_code == event_code.strip().upper())
        return self.db.scalar(stmt)

    def list_events(self, include_past: bool = False) -> list[Event]:
        stmt = select(Event)
        if not include_past:
            stmt = stmt.where(Event.date_time > utc_now())
        stmt = stmt.order_by(Event.date_time.asc())
        return list(self.db.scalars(stmt).all())

    def search(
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
        stmt = select(Event)
        if not include_past:
            stmt = stmt.where(Event.date_time > utc_now())
        if name:
            stmt = stmt.where(Event.name.ilike(f"%{name.strip()}%"))
        if venue:
            stmt = stmt.where(Event.venue.ilike(f"%{venue.strip()}%"))
        if category:
            stmt = stmt.where(Event.category.ilike(f"%{category.strip()}%"))
        if start_date is not None:
            stmt = stmt.where(Event.date_time >= ensure_utc(start_date))
        if end_date is not None:
            stmt = stmt.where(Event.date_time <= ensure_utc(end_date))
        if min_price is not None:
            stmt = stmt.where(Event.ticket_price >= min_price)
        if max_price is not None:
            stmt = stmt.where(Event.ticket_price <= max_price)

        stmt = stmt.order_by(Event.date_time.asc())
        return list(self.db.scalars(stmt).all())

    def create(self, data: dict) -> Event:
        event = Event(**data)
        self.db.add(event)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                f"Event code '{data.get('event_code', '')}' already exists"
            ) from exc
        self.db.refresh(event)
        return event

    def update(self, event: Event, updates: dict) -> Event:
        for field, value in updates.items():
            setattr(event, field, value)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            code = updates.get("event_code", event.event_code)
            raise ConflictError(f"Event code '{code}' already exists") from exc
        self.db.refresh(event)
        return event

    def delete(self, event: Event) -> None:
        self.db.delete(event)
        self.db.commit()

    def decrement_seats_atomically(self, event_id: int, tickets: int) -> bool:
        """Atomically deduct seats only when sufficient capacity exists."""
        stmt = (
            update(Event)
            .where(Event.id == event_id, Event.seats_available >= tickets)
            .values(seats_available=Event.seats_available - tickets)
        )
        result = self.db.execute(stmt)
        return (result.rowcount or 0) == 1
