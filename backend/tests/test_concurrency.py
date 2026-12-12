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

from app.core.exceptions import AppError, ConflictError
from app.core.security import hash_password
from app.db.base import Base
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserRegisterRequest
from app.schemas.event import EventCreate, EventUpdate
from app.services.auth_service import AuthService
from app.services.booking_service import BookingService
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

    def test_concurrent_duplicate_event_code_update_returns_conflict(
        self, concurrent_session_factory: sessionmaker
    ) -> None:
        future_dt = datetime.now(timezone.utc) + timedelta(days=10)
        setup_session = concurrent_session_factory()
        try:
            service = EventService(EventRepository(setup_session))
            ev1 = service.create_event(
                EventCreate(
                    event_code="UPD-RACE-1",
                    name="Event One",
                    venue="Hall 1",
                    category="concert",
                    date_time=future_dt,
                    ticket_price=500.0,
                    seats_available=50,
                )
            )
            ev2 = service.create_event(
                EventCreate(
                    event_code="UPD-RACE-2",
                    name="Event Two",
                    venue="Hall 2",
                    category="concert",
                    date_time=future_dt,
                    ticket_price=500.0,
                    seats_available=50,
                )
            )
            ids = [ev1.id, ev2.id]
        finally:
            setup_session.close()

        barrier = threading.Barrier(2)

        def attempt_update(event_id: int) -> str:
            session = concurrent_session_factory()
            try:
                service = EventService(EventRepository(session))
                barrier.wait()
                service.update_event(event_id, EventUpdate(event_code="SHARED-RACE-CODE"))
                return "updated"
            except ConflictError:
                return "conflict"
            finally:
                session.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt_update, ids))

        assert results.count("updated") == 1
        assert results.count("conflict") == 1


class TestConcurrentInventoryAndCancellation:
    """Concurrency tests for last-seat bookings, seat additions, and cancellations."""

    def _seed_event_and_user(
        self,
        factory: sessionmaker,
        *,
        event_code: str,
        seats: int,
    ) -> tuple[int, int]:
        session = factory()
        try:
            user = User(
                full_name="Concurrent Buyer",
                email=f"{event_code.lower()}@example.com",
                hashed_password=hash_password("BuyerPass123!"),
                role="user",
            )
            session.add(user)
            session.commit()
            session.refresh(user)

            event_service = EventService(EventRepository(session))
            event = event_service.create_event(
                EventCreate(
                    event_code=event_code,
                    name=f"Event {event_code}",
                    venue="Concurrency Arena",
                    category="concert",
                    date_time=datetime.now(timezone.utc) + timedelta(days=10),
                    ticket_price=500.0,
                    seats_available=seats,
                )
            )
            return user.id, event.id
        finally:
            session.close()

    def test_concurrent_bookings_for_last_available_seats_never_overbook(
        self, concurrent_session_factory: sessionmaker
    ) -> None:
        user_id, event_id = self._seed_event_and_user(
            concurrent_session_factory, event_code="LAST-SEAT", seats=2
        )
        workers = 6
        barrier = threading.Barrier(workers)

        def attempt_book() -> str:
            session = concurrent_session_factory()
            try:
                user = session.get(User, user_id)
                service = BookingService(
                    BookingRepository(session), EventRepository(session)
                )
                barrier.wait()
                service.book_tickets(user, event_id, 1)
                return "booked"
            except AppError:
                return "rejected"
            finally:
                session.close()

        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda _: attempt_book(), range(workers)))

        assert results.count("booked") == 2
        assert results.count("rejected") == workers - 2

        verify_session = concurrent_session_factory()
        try:
            event = EventRepository(verify_session).get_by_id(event_id)
            assert event is not None
            assert event.seats_available == 0
            bookings = BookingRepository(verify_session).list_by_user(user_id)
            assert len(bookings) == 2
        finally:
            verify_session.close()

    def test_concurrent_seat_additions_do_not_lose_updates(
        self, concurrent_session_factory: sessionmaker
    ) -> None:
        _user_id, event_id = self._seed_event_and_user(
            concurrent_session_factory, event_code="ADD-SEATS", seats=10
        )
        workers = 8
        barrier = threading.Barrier(workers)

        def attempt_add() -> None:
            session = concurrent_session_factory()
            try:
                service = BookingService(
                    BookingRepository(session), EventRepository(session)
                )
                barrier.wait()
                service.add_seats(event_id, 10)
            finally:
                session.close()

        with ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(lambda _: attempt_add(), range(workers)))

        verify_session = concurrent_session_factory()
        try:
            event = EventRepository(verify_session).get_by_id(event_id)
            assert event is not None
            assert event.seats_available == 10 + (workers * 10)
        finally:
            verify_session.close()

    def test_simultaneous_bookings_and_seat_additions_preserve_inventory(
        self, concurrent_session_factory: sessionmaker
    ) -> None:
        user_id, event_id = self._seed_event_and_user(
            concurrent_session_factory, event_code="MIX-INV", seats=20
        )
        book_workers = 5
        add_workers = 5
        barrier = threading.Barrier(book_workers + add_workers)

        def worker(kind: str) -> None:
            session = concurrent_session_factory()
            try:
                service = BookingService(
                    BookingRepository(session), EventRepository(session)
                )
                user = session.get(User, user_id)
                barrier.wait()
                if kind == "book":
                    service.book_tickets(user, event_id, 2)
                else:
                    service.add_seats(event_id, 10)
            finally:
                session.close()

        tasks = ["book"] * book_workers + ["add"] * add_workers
        with ThreadPoolExecutor(max_workers=len(tasks)) as pool:
            list(pool.map(worker, tasks))

        verify_session = concurrent_session_factory()
        try:
            event = EventRepository(verify_session).get_by_id(event_id)
            assert event is not None
            # 20 initial - (5 * 2 booked) + (5 * 10 added) = 60
            assert event.seats_available == 60
        finally:
            verify_session.close()

    def test_concurrent_cancellations_restore_seats_only_once(
        self, concurrent_session_factory: sessionmaker
    ) -> None:
        user_id, event_id = self._seed_event_and_user(
            concurrent_session_factory, event_code="CAN-RACE", seats=10
        )
        setup_session = concurrent_session_factory()
        try:
            user = setup_session.get(User, user_id)
            booking = BookingService(
                BookingRepository(setup_session), EventRepository(setup_session)
            ).book_tickets(user, event_id, 4)
            booking_id = booking.id
        finally:
            setup_session.close()

        workers = 6
        barrier = threading.Barrier(workers)

        def attempt_cancel() -> str:
            session = concurrent_session_factory()
            try:
                user = session.get(User, user_id)
                service = BookingService(
                    BookingRepository(session), EventRepository(session)
                )
                barrier.wait()
                service.cancel_booking(user, booking_id)
                return "cancelled"
            except ConflictError:
                return "conflict"
            finally:
                session.close()

        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda _: attempt_cancel(), range(workers)))

        assert results.count("cancelled") == 1
        assert results.count("conflict") == workers - 1

        verify_session = concurrent_session_factory()
        try:
            event = EventRepository(verify_session).get_by_id(event_id)
            assert event is not None
            assert event.seats_available == 10
        finally:
            verify_session.close()

    def test_concurrent_admin_price_and_date_update_during_booking_stays_consistent(
        self, concurrent_session_factory: sessionmaker
    ) -> None:
        from decimal import Decimal

        user_id, event_id = self._seed_event_and_user(
            concurrent_session_factory, event_code="PRICE-RACE", seats=20
        )
        new_price = 999.0
        barrier = threading.Barrier(2)

        def admin_update() -> None:
            session = concurrent_session_factory()
            try:
                service = EventService(EventRepository(session))
                barrier.wait()
                service.update_event(event_id, EventUpdate(ticket_price=new_price))
            finally:
                session.close()

        def user_book() -> str:
            session = concurrent_session_factory()
            try:
                user = session.get(User, user_id)
                service = BookingService(
                    BookingRepository(session), EventRepository(session)
                )
                barrier.wait()
                booking = service.book_tickets(user, event_id, 2)
                return str(Decimal(str(booking.total_price)))
            finally:
                session.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            f_admin = pool.submit(admin_update)
            f_book = pool.submit(user_book)
            f_admin.result()
            total_str = f_book.result()

        # Total booked price must match either the initial price (500*2=1000) or updated price (999*2=1998)
        assert Decimal(total_str) in (Decimal("1000.00"), Decimal("1998.00"))

    def test_concurrent_admin_moving_event_to_past_during_booking_and_cancel_stays_valid(
        self, concurrent_session_factory: sessionmaker
    ) -> None:
        user_id, event_id = self._seed_event_and_user(
            concurrent_session_factory, event_code="PAST-RACE", seats=20
        )
        # Create one initial booking to test concurrent cancellation vs moving event to past
        setup_session = concurrent_session_factory()
        try:
            user = setup_session.get(User, user_id)
            initial_booking = BookingService(
                BookingRepository(setup_session), EventRepository(setup_session)
            ).book_tickets(user, event_id, 2)
            booking_id = initial_booking.id
        finally:
            setup_session.close()

        barrier = threading.Barrier(2)
        past_dt = datetime.now(timezone.utc) - timedelta(hours=1)

        def admin_move_past() -> None:
            session = concurrent_session_factory()
            try:
                service = EventService(EventRepository(session))
                barrier.wait()
                service.update_event(event_id, EventUpdate(date_time=past_dt))
            finally:
                session.close()

        def user_cancel() -> str:
            session = concurrent_session_factory()
            try:
                user = session.get(User, user_id)
                service = BookingService(
                    BookingRepository(session), EventRepository(session)
                )
                barrier.wait()
                service.cancel_booking(user, booking_id)
                return "cancelled"
            except AppError:
                return "rejected"
            finally:
                session.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            f_admin = pool.submit(admin_move_past)
            f_cancel = pool.submit(user_cancel)
            f_admin.result()
            cancel_outcome = f_cancel.result()

        assert cancel_outcome in ("cancelled", "rejected")
        verify_session = concurrent_session_factory()
        try:
            event = EventRepository(verify_session).get_by_id(event_id)
            booking = BookingRepository(verify_session).get_by_id(booking_id)
            assert event is not None and booking is not None
            expected_seats = 20 if cancel_outcome == "cancelled" else 18
            assert event.seats_available == expected_seats
        finally:
            verify_session.close()
