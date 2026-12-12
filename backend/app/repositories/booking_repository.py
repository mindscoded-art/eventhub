from sqlalchemy import select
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
        total_price: float,
    ) -> Booking:
        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            total_price=total_price,
            status="confirmed",
        )
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        # Ensure relationship is populated for serialization
        return self.get_by_id(booking.id) or booking

    def save(self, booking: Booking) -> Booking:
        self.db.commit()
        self.db.refresh(booking)
        return self.get_by_id(booking.id) or booking
