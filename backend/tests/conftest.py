import os
import tempfile
from pathlib import Path
from typing import Generator

# Set an isolated test-only JWT signing secret before importing application modules.
os.environ["SECRET_KEY"] = "test-only-isolated-jwt-signing-secret-min-32-chars!"
os.environ["SEED_DEMO_DATA"] = "false"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import create_app
from app.models.user import User

get_settings.cache_clear()


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    """Provide an isolated file-backed SQLite database session per test."""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    database_url = f"sqlite:///{db_path}"

    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()
        Path(db_path).unlink(missing_ok=True)


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Provide a FastAPI TestClient wired to the isolated test database."""
    app = create_app(seed_on_startup=False)

    def override_get_db() -> Generator[Session, None, None]:
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def regular_user(db_session: Session) -> User:
    """Create and persist a standard user in the test database."""
    user = User(
        full_name="Suyash User",
        email="user@example.com",
        hashed_password=hash_password("UserPass123!"),
        role="user",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def admin_user(db_session: Session) -> User:
    """Create and persist an admin user in the test database."""
    admin = User(
        full_name="Admin User",
        email="admin@example.com",
        hashed_password=hash_password("AdminPass123!"),
        role="admin",
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin


def get_auth_headers(client: TestClient, email: str, password: str) -> dict[str, str]:
    """Authenticate a user via the login endpoint and return Bearer headers."""
    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def user_headers(client: TestClient, regular_user: User) -> dict[str, str]:
    """Return authorization headers for the regular test user."""
    return get_auth_headers(client, regular_user.email, "UserPass123!")


@pytest.fixture()
def admin_headers(client: TestClient, admin_user: User) -> dict[str, str]:
    """Return authorization headers for the admin test user."""
    return get_auth_headers(client, admin_user.email, "AdminPass123!")
