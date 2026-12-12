from decimal import Decimal, ROUND_HALF_UP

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

    def book_tickets(self, user: User, event_id: int, tickets: int) -> Booking:
        event = self.event_repo.get_by_id(event_id)
        if event is None:
            raise NotFoundError(f"Event with id {event_id} not found")

        if ensure_utc(event.date_time) <= utc_now():
            raise AppError("Past events cannot be booked", status_code=400)

        if tickets > event.seats_available:
            raise AppError(
                f"Requested {tickets} tickets, but only {event.seats_available} seats available",
                status_code=400,
            )

        # Preserve exact monetary snapshot at booking time using Decimal arithmetic.
        total_price = (Decimal(str(event.ticket_price)) * tickets).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        # Execute seat deduction and booking creation within a single atomic transaction.
        try:
            if not self.event_repo.decrement_seats_atomically(event.id, tickets):
                self.booking_repo.db.rollback()
                raise AppError(
                    f"Requested {tickets} tickets, but insufficient seats remain",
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
        booking = self.booking_repo.get_by_id(booking_id)
        if booking is None:
            raise NotFoundError(f"Booking with id {booking_id} not found")

        if booking.user_id != user.id:
            raise ForbiddenError("Only the user who made this booking can cancel it")

        if booking.status == "cancelled":
            raise ConflictError("Booking is already cancelled")

        if ensure_utc(booking.event.date_time) <= utc_now():
            raise AppError(
                "Cannot cancel a booking after the event has already started",
                status_code=400,
            )

        # Atomically transition confirmed -> cancelled and restore seats in one transaction
        # so concurrent cancel calls cannot restore inventory more than once.
        try:
            if not self.booking_repo.mark_cancelled_atomically(booking.id, user.id):
                self.booking_repo.db.rollback()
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
