from decimal import Decimal

from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from app.models.booking import Booking


class BookingRepository:
    """Data-access layer for Booking entities."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, booking_id: int) -> Booking | None:
        stmt = (
            select(Booking)
            .options(joinedload(Booking.event))
            .where(Booking.id == booking_id)
        )
        return self.db.scalar(stmt)

    def list_by_user(self, user_id: int) -> list[Booking]:
        stmt = (
            select(Booking)
            .options(joinedload(Booking.event))
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(self.db.scalars(stmt).all())

    def create(
        self,
        *,
        user_id: int,
        event_id: int,
        tickets: int,
        total_price: Decimal,
        commit: bool = True,
    ) -> Booking:
        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            total_price=total_price,
            status="confirmed",
        )
        self.db.add(booking)
        if commit:
            self.db.commit()
            self.db.refresh(booking)
            return self.get_by_id(booking.id) or booking
        self.db.flush()
        return booking

    def mark_cancelled_atomically(self, booking_id: int, user_id: int) -> bool:
        """Atomically transition a confirmed booking to cancelled for its owner."""
        stmt = (
            update(Booking)
            .where(
                Booking.id == booking_id,
                Booking.user_id == user_id,
                Booking.status == "confirmed",
            )
            .values(status="cancelled")
        )
        result = self.db.execute(stmt)
        return (result.rowcount or 0) == 1
