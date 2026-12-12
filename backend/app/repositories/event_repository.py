from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.datetime_utils import ensure_utc, utc_now
from app.core.exceptions import ConflictError
from app.models.booking import Booking
from app.models.event import Event


def _to_decimal_money(value: float | Decimal) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class EventRepository:
    """Data-access layer for Event entities."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, event_id: int) -> Event | None:
        return self.db.get(Event, event_id)

    def get_by_code(self, event_code: str) -> Event | None:
        stmt = select(Event).where(Event.event_code == event_code.strip().upper())
        return self.db.scalar(stmt)

    def has_bookings(self, event_id: int) -> bool:
        stmt = select(Booking.id).where(Booking.event_id == event_id).limit(1)
        return self.db.scalar(stmt) is not None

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
            stmt = stmt.where(Event.ticket_price >= _to_decimal_money(min_price))
        if max_price is not None:
            stmt = stmt.where(Event.ticket_price <= _to_decimal_money(max_price))

        stmt = stmt.order_by(Event.date_time.asc())
        return list(self.db.scalars(stmt).all())

    def create(self, data: dict) -> Event:
        normalized = dict(data)
        if "ticket_price" in normalized and normalized["ticket_price"] is not None:
            normalized["ticket_price"] = _to_decimal_money(normalized["ticket_price"])
        event = Event(**normalized)
        self.db.add(event)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                f"Event code '{normalized.get('event_code', '')}' already exists"
            ) from exc
        self.db.refresh(event)
        return event

    def update(self, event: Event, updates: dict) -> Event:
        for field, value in updates.items():
            if field == "ticket_price" and value is not None:
                value = _to_decimal_money(value)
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
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Cannot delete event with existing bookings; booking history must be preserved"
            ) from exc

    def decrement_seats_atomically(
        self,
        event_id: int,
        tickets: int,
        *,
        now: datetime | None = None,
        expected_price: Decimal | None = None,
    ) -> bool:
        """Atomically deduct seats only when capacity, start time, and price match."""
        current_time = now or utc_now()
        conditions = [
            Event.id == event_id,
            Event.seats_available >= tickets,
            Event.date_time > current_time,
        ]
        if expected_price is not None:
            conditions.append(Event.ticket_price == expected_price)

        stmt = (
            update(Event)
            .where(*conditions)
            .values(seats_available=Event.seats_available - tickets)
            .execution_options(synchronize_session=False)
        )
        result = self.db.execute(stmt)
        return (result.rowcount or 0) == 1

    def increment_seats_atomically(
        self, event_id: int, seats: int, *, commit: bool = True
    ) -> Event | None:
        """Atomically add seats in the database to prevent lost updates under concurrency."""
        stmt = (
            update(Event)
            .where(Event.id == event_id)
            .values(seats_available=Event.seats_available + seats)
            .execution_options(synchronize_session=False)
        )
        result = self.db.execute(stmt)
        if (result.rowcount or 0) != 1:
            self.db.rollback()
            return None
        if commit:
            self.db.commit()
        self.db.expire_all()
        return self.get_by_id(event_id)
