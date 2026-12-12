from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient


def _future_iso(days: int = 10) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def _past_iso(days: int = 1) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def _create_event(
    client: TestClient,
    admin_headers: dict[str, str],
    *,
    event_code: str = "BOOK-101",
    date_time: str | None = None,
    ticket_price: float = 500.0,
    seats_available: int = 10,
) -> dict:
    response = client.post(
        "/api/events",
        json={
            "event_code": event_code,
            "name": f"Event {event_code}",
            "venue": "Grand Hall",
            "category": "concert",
            "date_time": date_time or _future_iso(7),
            "ticket_price": ticket_price,
            "seats_available": seats_available,
        },
        headers=admin_headers,
    )
    assert response.status_code == 201, response.text
    return response.json()


class TestBookTickets:
    """Tests for POST /api/events/{id}/book and booking business rules."""

    def test_book_tickets_success_updates_seats_and_records_snapshot_price(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(
            client, admin_headers, event_code="BK-1", ticket_price=750.0, seats_available=10
        )

        book_resp = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 3},
            headers=user_headers,
        )
        assert book_resp.status_code == 201
        booking = book_resp.json()
        assert booking["event_id"] == event["id"]
        assert booking["tickets"] == 3
        assert booking["total_price"] == 2250.0
        assert booking["status"] == "confirmed"
        assert "booked_at" in booking
        assert booking["event"]["event_code"] == "BK-1"

        # Seats decreased by 3
        events = client.get("/api/events", headers=user_headers).json()
        matched = next(ev for ev in events if ev["id"] == event["id"])
        assert matched["seats_available"] == 7

        # Updating event price later must not alter historical booking total_price
        client.put(
            f"/api/events/{event['id']}",
            json={"ticket_price": 1200.0},
            headers=admin_headers,
        )
        my_bookings = client.get("/api/bookings/me", headers=user_headers).json()
        assert my_bookings[0]["total_price"] == 2250.0

    def test_book_invalid_ticket_counts_rejected_without_changing_seats(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, event_code="BK-INV", seats_available=5)

        for bad_payload in [{"tickets": 0}, {"tickets": -2}, {"tickets": 1.5}]:
            resp = client.post(
                f"/api/events/{event['id']}/book",
                json=bad_payload,
                headers=user_headers,
            )
            assert resp.status_code == 422

        # Exceeding available seats
        too_many = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 6},
            headers=user_headers,
        )
        assert too_many.status_code == 400
        assert "seats" in too_many.json()["detail"].lower()

        # Verify seats_available remained untouched
        events = client.get("/api/events", headers=user_headers).json()
        matched = next(ev for ev in events if ev["id"] == event["id"])
        assert matched["seats_available"] == 5

    def test_book_past_event_rejected(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        past_event = _create_event(
            client,
            admin_headers,
            event_code="PAST-BK",
            date_time=_past_iso(2),
            seats_available=20,
        )
        resp = client.post(
            f"/api/events/{past_event['id']}/book",
            json={"tickets": 1},
            headers=user_headers,
        )
        assert resp.status_code == 400
        assert "past" in resp.json()["detail"].lower()

    def test_book_nonexistent_event_returns_404(
        self, client: TestClient, user_headers: dict[str, str]
    ) -> None:
        resp = client.post(
            "/api/events/99999/book",
            json={"tickets": 1},
            headers=user_headers,
        )
        assert resp.status_code == 404

    def test_book_requires_authentication(self, client: TestClient) -> None:
        resp = client.post("/api/events/1/book", json={"tickets": 1})
        assert resp.status_code == 401


class TestAddSeats:
    """Tests for POST /api/events/{id}/add-seats."""

    def test_admin_can_add_seats(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, event_code="SEATS-1", seats_available=10)
        resp = client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 50},
            headers=admin_headers,
        )
        assert resp.status_code == 200
        assert resp.json()["seats_available"] == 60

        events = client.get("/api/events", headers=user_headers).json()
        matched = next(ev for ev in events if ev["id"] == event["id"])
        assert matched["seats_available"] == 60

    def test_regular_user_cannot_add_seats(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, event_code="SEATS-2", seats_available=10)
        resp = client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 20},
            headers=user_headers,
        )
        assert resp.status_code == 403

    def test_add_seats_invalid_count_rejected(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        event = _create_event(client, admin_headers, event_code="SEATS-3", seats_available=10)
        resp = client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 0},
            headers=admin_headers,
        )
        assert resp.status_code == 422

    def test_booking_rolls_back_seat_deduction_when_booking_creation_fails(
        self,
        db_session,
        regular_user,
        admin_headers: dict[str, str],
        client: TestClient,
        monkeypatch,
    ) -> None:
        event = _create_event(client, admin_headers, event_code="ROLLBACK-1", seats_available=10)

        from app.repositories.booking_repository import BookingRepository
        from app.repositories.event_repository import EventRepository
        from app.services.booking_service import BookingService

        booking_repo = BookingRepository(db_session)
        event_repo = EventRepository(db_session)
        service = BookingService(booking_repo, event_repo)

        def fail_create(*args, **kwargs):
            raise RuntimeError("Simulated database failure")

        monkeypatch.setattr(booking_repo, "create", fail_create)

        import pytest

        with pytest.raises(RuntimeError, match="Simulated database failure"):
            service.book_tickets(regular_user, event["id"], 3)

        db_session.expire_all()
        persisted_event = event_repo.get_by_id(event["id"])
        assert persisted_event is not None
        assert persisted_event.seats_available == 10

    def test_monetary_precision_for_decimal_ticket_prices(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(
            client,
            admin_headers,
            event_code="MONEY-1",
            ticket_price=19.99,
            seats_available=20,
        )
        resp = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 7},
            headers=user_headers,
        )
        assert resp.status_code == 201
        assert resp.json()["total_price"] == 139.93

    def test_booking_rejects_event_moved_to_past_before_atomic_deduction(
        self,
        db_session,
        regular_user,
        admin_headers: dict[str, str],
        client: TestClient,
        monkeypatch,
    ) -> None:
        event = _create_event(client, admin_headers, event_code="INTERLEAVE-PAST", seats_available=10)

        from sqlalchemy import update
        from app.models.event import Event
        from app.core.exceptions import AppError
        from app.repositories.booking_repository import BookingRepository
        from app.repositories.event_repository import EventRepository
        from app.services.booking_service import BookingService
        import pytest

        booking_repo = BookingRepository(db_session)
        event_repo = EventRepository(db_session)
        service = BookingService(booking_repo, event_repo)

        orig_decrement = event_repo.decrement_seats_atomically

        def move_to_past_then_decrement(event_id: int, tickets: int, **kwargs):
            # Simulate concurrent admin update moving event start time into the past
            db_session.execute(
                update(Event)
                .where(Event.id == event_id)
                .values(date_time=datetime.now(timezone.utc) - timedelta(minutes=5))
            )
            return orig_decrement(event_id, tickets, **kwargs)

        monkeypatch.setattr(event_repo, "decrement_seats_atomically", move_to_past_then_decrement)

        with pytest.raises(AppError, match="started|past|available|cannot"):
            service.book_tickets(regular_user, event["id"], 2)

        db_session.expire_all()
        persisted = event_repo.get_by_id(event["id"])
        assert persisted is not None
        assert persisted.seats_available == 10


class TestMyBookingsAndCancellation:
    """Tests for GET /api/bookings/me and POST /api/bookings/{id}/cancel."""

    def test_my_bookings_returns_only_current_users_bookings(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, event_code="ME-1", seats_available=20)

        # Second user registers and logs in
        client.post(
            "/api/auth/register",
            json={
                "full_name": "Other User",
                "email": "other@example.com",
                "password": "OtherPassword123!",
            },
        )
        other_token = client.post(
            "/api/auth/login",
            json={"email": "other@example.com", "password": "OtherPassword123!"},
        ).json()["access_token"]
        other_headers = {"Authorization": f"Bearer {other_token}"}

        client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=user_headers)
        client.post(f"/api/events/{event['id']}/book", json={"tickets": 4}, headers=other_headers)

        user_bookings = client.get("/api/bookings/me", headers=user_headers).json()
        assert len(user_bookings) == 1
        assert user_bookings[0]["tickets"] == 2

        other_bookings = client.get("/api/bookings/me", headers=other_headers).json()
        assert len(other_bookings) == 1
        assert other_bookings[0]["tickets"] == 4

    def test_cancel_booking_returns_seats_and_cannot_cancel_twice(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, event_code="CAN-1", seats_available=10)
        booking = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 4},
            headers=user_headers,
        ).json()

        cancel_resp = client.post(
            f"/api/bookings/{booking['id']}/cancel",
            headers=user_headers,
        )
        assert cancel_resp.status_code == 200
        assert cancel_resp.json()["status"] == "cancelled"

        # Seats returned to 10
        events = client.get("/api/events", headers=user_headers).json()
        matched = next(ev for ev in events if ev["id"] == event["id"])
        assert matched["seats_available"] == 10

        # Cannot cancel twice
        second_cancel = client.post(
            f"/api/bookings/{booking['id']}/cancel",
            headers=user_headers,
        )
        assert second_cancel.status_code == 409
        assert "already cancelled" in second_cancel.json()["detail"].lower()

        # Seats must still be 10
        events_after = client.get("/api/events", headers=user_headers).json()
        matched_after = next(ev for ev in events_after if ev["id"] == event["id"])
        assert matched_after["seats_available"] == 10

    def test_other_user_or_admin_cannot_cancel_someones_booking(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(client, admin_headers, event_code="CAN-OWN", seats_available=10)
        booking = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 2},
            headers=user_headers,
        ).json()

        admin_attempt = client.post(
            f"/api/bookings/{booking['id']}/cancel",
            headers=admin_headers,
        )
        assert admin_attempt.status_code == 403

    def test_cannot_cancel_booking_after_event_starts(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = _create_event(
            client,
            admin_headers,
            event_code="CAN-PAST",
            date_time=_future_iso(3),
            seats_available=10,
        )
        booking = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 2},
            headers=user_headers,
        ).json()

        # Move event date_time to the past
        client.put(
            f"/api/events/{event['id']}",
            json={"date_time": _past_iso(1)},
            headers=admin_headers,
        )

        cancel_resp = client.post(
            f"/api/bookings/{booking['id']}/cancel",
            headers=user_headers,
        )
        assert cancel_resp.status_code == 400
        assert "started" in cancel_resp.json()["detail"].lower()

    def test_cancel_rejects_event_moved_to_past_before_atomic_cancellation(
        self,
        db_session,
        regular_user,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
        client: TestClient,
        monkeypatch,
    ) -> None:
        event = _create_event(
            client,
            admin_headers,
            event_code="CAN-RACE-PAST",
            date_time=_future_iso(3),
            seats_available=10,
        )
        booking = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 2},
            headers=user_headers,
        ).json()

        from sqlalchemy import update
        from app.models.event import Event
        from app.core.exceptions import AppError
        from app.repositories.booking_repository import BookingRepository
        from app.repositories.event_repository import EventRepository
        from app.services.booking_service import BookingService
        import pytest

        booking_repo = BookingRepository(db_session)
        event_repo = EventRepository(db_session)
        service = BookingService(booking_repo, event_repo)

        orig_mark = booking_repo.mark_cancelled_atomically

        def move_to_past_then_cancel(booking_id: int, user_id: int, **kwargs):
            db_session.execute(
                update(Event)
                .where(Event.id == event["id"])
                .values(date_time=datetime.now(timezone.utc) - timedelta(minutes=5))
            )
            return orig_mark(booking_id, user_id, **kwargs)

        monkeypatch.setattr(booking_repo, "mark_cancelled_atomically", move_to_past_then_cancel)

        with pytest.raises(AppError, match="started|cancelled|past"):
            service.cancel_booking(regular_user, booking["id"])

        db_session.expire_all()
        persisted_booking = booking_repo.get_by_id(booking["id"])
        persisted_event = event_repo.get_by_id(event["id"])
        assert persisted_booking is not None and persisted_booking.status == "confirmed"
        assert persisted_event is not None and persisted_event.seats_available == 8
