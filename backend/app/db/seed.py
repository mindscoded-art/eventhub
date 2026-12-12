from datetime import timedelta

from sqlalchemy.orm import Session

from app.core.datetime_utils import utc_now
from app.core.security import hash_password
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository


def seed_initial_data(db: Session) -> None:
    """Seed default demo accounts and sample upcoming events when empty."""
    user_repo = UserRepository(db)

    if user_repo.get_by_email("admin@eventhub.com") is None:
        user_repo.create(
            full_name="EventHub Admin",
            email="admin@eventhub.com",
            hashed_password=hash_password("Admin@123"),
            role="admin",
        )

    if user_repo.get_by_email("suyash@eventhub.com") is None:
        user_repo.create(
            full_name="Suyash Dwivedi",
            email="suyash@eventhub.com",
            hashed_password=hash_password("User@123"),
            role="user",
        )

    event_repo = EventRepository(db)
    if not event_repo.list_events(include_past=True):
        now = utc_now()
        sample_events = [
            {
                "event_code": "CON-2027-01",
                "name": "Arijit Singh Symphony Tour",
                "venue": "Jawaharlal Nehru Stadium, New Delhi",
                "category": "concert",
                "date_time": now + timedelta(days=7),
                "ticket_price": 2499.0,
                "seats_available": 180,
            },
            {
                "event_code": "CONF-2027-02",
                "name": "PyCon & FastAPI Architecture Summit",
                "venue": "BIEC Convention Hall, Bengaluru",
                "category": "conference",
                "date_time": now + timedelta(days=14),
                "ticket_price": 1799.0,
                "seats_available": 95,
            },
            {
                "event_code": "SPT-2027-03",
                "name": "Premier T20 Night Clash",
                "venue": "Wankhede Stadium, Mumbai",
                "category": "sports",
                "date_time": now + timedelta(days=21),
                "ticket_price": 1250.0,
                "seats_available": 250,
            },
            {
                "event_code": "THT-2027-04",
                "name": "Mughal-e-Azam: The Grand Musical",
                "venue": "Nita Mukesh Ambani Cultural Centre, Mumbai",
                "category": "theatre",
                "date_time": now + timedelta(days=30),
                "ticket_price": 1500.0,
                "seats_available": 60,
            },
            {
                "event_code": "CON-2027-05",
                "name": "Indie Acoustic Sunset Sessions",
                "venue": "DLF CyberHub Amphitheatre, Gurugram",
                "category": "concert",
                "date_time": now + timedelta(days=4),
                "ticket_price": 799.0,
                "seats_available": 8,
            },
        ]
        for event_data in sample_events:
            event_repo.create(event_data)
