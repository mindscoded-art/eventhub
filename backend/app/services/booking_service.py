from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import text

from app.core.datetime_utils import ensure_utc, utc_now
from app.core.exceptions import AppError, ConflictError, ForbiddenError, NotFoundError
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository


class BookingService:
    """Business logic for ticket booking, seat management, and cancellation."""

    def __init__(
        self,
        booking_repo: BookingRepository,
        event_repo: EventRepository,
    ) -> None:
        self.booking_repo = booking_repo
        self.event_repo = event_repo

    def _begin_write_transaction(self) -> None:
        """Acquire an immediate SQLite write lock to prevent stale reads across writers."""
        db = self.booking_repo.db
        bind = db.get_bind()
        if bind is not None and bind.dialect.name == "sqlite" and not db.in_transaction():
            db.execute(text("BEGIN IMMEDIATE"))

    def book_tickets(self, user: User, event_id: int, tickets: int) -> Booking:
        try:
            self._begin_write_transaction()

            event = self.event_repo.get_by_id(event_id)
            if event is None:
                raise NotFoundError(f"Event with id {event_id} not found")

            now = utc_now()
            if ensure_utc(event.date_time) <= now:
                raise AppError("Past events cannot be booked", status_code=400)

            if tickets > event.seats_available:
                raise AppError(
                    f"Requested {tickets} tickets, but only {event.seats_available} seats available",
                    status_code=400,
                )

            # Preserve exact monetary snapshot at booking time using Decimal arithmetic.
            unit_price = Decimal(str(event.ticket_price)).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP,
            )
            total_price = (unit_price * tickets).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP,
            )

            # Guard against concurrent price, start-time, or seat changes at the SQL level.
            if not self.event_repo.decrement_seats_atomically(
                event.id,
                tickets,
                now=now,
                expected_price=unit_price,
            ):
                raise AppError(
                    "Unable to complete booking: event started, price changed, or insufficient seats remain",
                    status_code=400,
                )

            booking = self.booking_repo.create(
                user_id=user.id,
                event_id=event.id,
                tickets=tickets,
                total_price=total_price,
                commit=False,
            )
            self.booking_repo.db.commit()
        except Exception:
            self.booking_repo.db.rollback()
            raise

        self.booking_repo.db.expire_all()
        return self.booking_repo.get_by_id(booking.id) or booking

    def add_seats(self, event_id: int, seats: int) -> Event:
        updated = self.event_repo.increment_seats_atomically(event_id, seats, commit=True)
        if updated is None:
            raise NotFoundError(f"Event with id {event_id} not found")
        return updated

    def list_my_bookings(self, user: User) -> list[Booking]:
        return self.booking_repo.list_by_user(user.id)

    def cancel_booking(self, user: User, booking_id: int) -> Booking:
        try:
            self._begin_write_transaction()

            booking = self.booking_repo.get_by_id(booking_id)
            if booking is None:
                raise NotFoundError(f"Booking with id {booking_id} not found")

            if booking.user_id != user.id:
                raise ForbiddenError("Only the user who made this booking can cancel it")

            if booking.status == "cancelled":
                raise ConflictError("Booking is already cancelled")

            now = utc_now()
            if ensure_utc(booking.event.date_time) <= now:
                raise AppError(
                    "Cannot cancel a booking after the event has already started",
                    status_code=400,
                )

            # Atomically verify event start time + transition confirmed -> cancelled
            # and restore seats inside the same transaction.
            if not self.booking_repo.mark_cancelled_atomically(
                booking.id, user.id, now=now
            ):
                self.booking_repo.db.expire_all()
                refreshed = self.booking_repo.get_by_id(booking.id)
                if refreshed is not None and ensure_utc(refreshed.event.date_time) <= utc_now():
                    raise AppError(
                        "Cannot cancel a booking after the event has already started",
                        status_code=400,
                    )
                raise ConflictError("Booking is already cancelled")

            self.event_repo.increment_seats_atomically(
                booking.event_id, booking.tickets, commit=False
            )
            self.booking_repo.db.commit()
        except Exception:
            self.booking_repo.db.rollback()
            raise

        self.booking_repo.db.expire_all()
        return self.booking_repo.get_by_id(booking.id) or booking
