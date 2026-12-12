import os
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Generator

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.core.exceptions import ConflictError
from app.db.base import Base
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserRegisterRequest
from app.schemas.event import EventCreate
from app.services.auth_service import AuthService
from app.services.event_service import EventService


@pytest.fixture()
def concurrent_session_factory() -> Generator[sessionmaker, None, None]:
    """Provide an independent session factory backed by a temporary SQLite file."""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    database_url = f"sqlite:///{db_path}"

    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False, "timeout": 30},
    )

    @event.listens_for(engine, "connect")
    def _configure_sqlite(dbapi_conn, _record) -> None:
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    try:
        yield factory
    finally:
        engine.dispose()
        Path(db_path).unlink(missing_ok=True)


class TestConcurrentUniqueness:
    """Concurrency tests for duplicate registration and event code uniqueness."""

    def test_concurrent_duplicate_user_registration_returns_conflict(
        self, concurrent_session_factory: sessionmaker
    ) -> None:
        workers = 5
        barrier = threading.Barrier(workers)

        def attempt_register() -> str:
            session = concurrent_session_factory()
            try:
                service = AuthService(UserRepository(session))
                payload = UserRegisterRequest(
                    full_name="Race User",
                    email="race@example.com",
                    password="StrongPassword123!",
                )
                barrier.wait()
                service.register(payload)
                return "created"
            except ConflictError:
                return "conflict"
            finally:
                session.close()

        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda _: attempt_register(), range(workers)))

        assert results.count("created") == 1
        assert results.count("conflict") == workers - 1

    def test_concurrent_duplicate_event_creation_returns_conflict(
        self, concurrent_session_factory: sessionmaker
    ) -> None:
        workers = 5
        barrier = threading.Barrier(workers)
        future_dt = datetime.now(timezone.utc) + timedelta(days=10)

        def attempt_create() -> str:
            session = concurrent_session_factory()
            try:
                service = EventService(EventRepository(session))
                payload = EventCreate(
                    event_code="RACE-EVT-01",
                    name="Concurrent Event",
                    venue="Main Arena",
                    category="concert",
                    date_time=future_dt,
                    ticket_price=999.0,
                    seats_available=50,
                )
                barrier.wait()
                service.create_event(payload)
                return "created"
            except ConflictError:
                return "conflict"
            finally:
                session.close()

        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda _: attempt_create(), range(workers)))

        assert results.count("created") == 1
        assert results.count("conflict") == workers - 1
