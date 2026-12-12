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

        total_price = round(event.ticket_price * tickets, 2)
        if not self.event_repo.decrement_seats_atomically(event.id, tickets):
            raise AppError(
                f"Requested {tickets} tickets, but insufficient seats remain",
                status_code=400,
            )

        return self.booking_repo.create(
            user_id=user.id,
            event_id=event.id,
            tickets=tickets,
            total_price=total_price,
        )

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self.event_repo.get_by_id(event_id)
        if event is None:
            raise NotFoundError(f"Event with id {event_id} not found")

        return self.event_repo.update(
            event,
            {"seats_available": event.seats_available + seats},
        )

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

        booking.status = "cancelled"
        booking.event.seats_available += booking.tickets
        return self.booking_repo.save(booking)
