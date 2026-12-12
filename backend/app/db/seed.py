from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.repositories.user_repository import UserRepository


def seed_initial_data(db: Session) -> None:
    """Seed default demo accounts when the database is empty."""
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
