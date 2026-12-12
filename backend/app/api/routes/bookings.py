from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.booking import BookingResponse
from app.services.booking_service import BookingService

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


def _get_booking_service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(BookingRepository(db), EventRepository(db))


@router.get("/me", response_model=list[BookingResponse])
def get_my_bookings(
    current_user: User = Depends(get_current_user),
    service: BookingService = Depends(_get_booking_service),
) -> list[BookingResponse]:
    """Return all bookings belonging to the currently logged-in user."""
    bookings = service.list_my_bookings(current_user)
    return [BookingResponse.model_validate(b) for b in bookings]


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    service: BookingService = Depends(_get_booking_service),
) -> BookingResponse:
    """Cancel a booking owned by the current user before the event starts."""
    booking = service.cancel_booking(current_user, booking_id)
    return BookingResponse.model_validate(booking)
