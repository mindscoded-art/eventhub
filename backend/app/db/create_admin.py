import argparse
import getpass

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.repositories.user_repository import UserRepository


def create_admin_user(full_name: str, email: str, password: str) -> None:
    """Create a new administrator account or promote an existing user."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        repo = UserRepository(db)
        normalized_email = email.strip().lower()
        existing = repo.get_by_email(normalized_email)
        if existing is not None:
            existing.role = "admin"
            existing.hashed_password = hash_password(password)
            existing.full_name = full_name.strip()
            db.commit()
            print(f"Updated existing user '{normalized_email}' to admin.")
            return

        repo.create(
            full_name=full_name.strip(),
            email=normalized_email,
            hashed_password=hash_password(password),
            role="admin",
        )
        print(f"Created admin account '{normalized_email}'.")
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Create an EventHub administrator account.")
    parser.add_argument("--name", required=True, help="Administrator full name")
    parser.add_argument("--email", required=True, help="Administrator email address")
    parser.add_argument(
        "--password",
        default=None,
        help="Administrator password (omit to enter securely via prompt)",
    )
    args = parser.parse_args()
    password = args.password or getpass.getpass("Admin password: ")
    if len(password.encode("utf-8")) < 6 or len(password.encode("utf-8")) > 72:
        raise SystemExit("Password must be between 6 and 72 bytes.")
    create_admin_user(args.name, args.email, password)


if __name__ == "__main__":
    main()
