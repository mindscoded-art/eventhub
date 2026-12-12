from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.seed import seed_initial_data
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository


def _future_iso(days: int = 5) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


class TestEdgeCasesAndIntegrity:
    """Additional edge-case, concurrency-safety, and seeding tests."""

    def test_health_check(self, client: TestClient) -> None:
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}

    def test_boolean_tickets_and_seats_rejected(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = client.post(
            "/api/events",
            json={
                "event_code": "BOOL-1",
                "name": "Boolean Guard Event",
                "venue": "Main Arena",
                "category": "sports",
                "date_time": _future_iso(5),
                "ticket_price": 400.0,
                "seats_available": 10,
            },
            headers=admin_headers,
        ).json()

        book_bool = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": True},
            headers=user_headers,
        )
        assert book_bool.status_code == 422

        seats_bool = client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": True},
            headers=admin_headers,
        )
        assert seats_bool.status_code == 422

    def test_booking_all_remaining_seats_marks_sold_out_and_blocks_next(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        event = client.post(
            "/api/events",
            json={
                "event_code": "SELLOUT-1",
                "name": "Limited Show",
                "venue": "Studio Theatre",
                "category": "theatre",
                "date_time": _future_iso(6),
                "ticket_price": 999.0,
                "seats_available": 3,
            },
            headers=admin_headers,
        ).json()

        ok = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 3},
            headers=user_headers,
        )
        assert ok.status_code == 201

        sold_out = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 1},
            headers=user_headers,
        )
        assert sold_out.status_code == 400
        assert "0 seats available" in sold_out.json()["detail"].lower()

    def test_combined_search_filters_and_delete_event_with_bookings(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        ev = client.post(
            "/api/events",
            json={
                "event_code": "COMBO-1",
                "name": "Jazz Evening Gala",
                "venue": "Blue Note Hall",
                "category": "concert",
                "date_time": _future_iso(8),
                "ticket_price": 1500.0,
                "seats_available": 20,
            },
            headers=admin_headers,
        ).json()

        client.post(
            f"/api/events/{ev['id']}/book",
            json={"tickets": 2},
            headers=user_headers,
        )

        search_resp = client.get(
            "/api/events/search",
            params={
                "name": "jazz",
                "venue": "blue",
                "category": "concert",
                "min_price": 1000,
                "max_price": 2000,
            },
            headers=user_headers,
        )
        assert search_resp.status_code == 200
        assert len(search_resp.json()) == 1

        delete_resp = client.delete(f"/api/events/{ev['id']}", headers=admin_headers)
        assert delete_resp.status_code == 409
        assert "booking" in delete_resp.json()["detail"].lower()

        # Booking history must remain intact
        bookings = client.get("/api/bookings/me", headers=user_headers).json()
        assert len(bookings) == 1
        assert bookings[0]["event"]["event_code"] == "COMBO-1"

    def test_seed_initial_data_is_idempotent(self, db_session: Session) -> None:
        seed_initial_data(db_session)
        seed_initial_data(db_session)

        assert UserRepository(db_session).get_by_email("admin@eventhub.com") is not None
        assert UserRepository(db_session).get_by_email("suyash@eventhub.com") is not None
        assert len(EventRepository(db_session).list_events(include_past=True)) == 5

    def test_fresh_sqlite_database_has_monetary_columns_and_constraints(
        self, tmp_path
    ) -> None:
        from sqlalchemy import create_engine, inspect
        from app.db.base import Base

        db_file = tmp_path / "fresh_schema.db"
        engine = create_engine(f"sqlite:///{db_file}")
        try:
            Base.metadata.create_all(bind=engine)
            inspector = inspect(engine)

            event_cols = {col["name"]: col for col in inspector.get_columns("events")}
            booking_cols = {col["name"]: col for col in inspector.get_columns("bookings")}
            assert "NUMERIC" in str(event_cols["ticket_price"]["type"]).upper()
            assert "NUMERIC" in str(booking_cols["total_price"]["type"]).upper()

            event_checks = {ck["name"] for ck in inspector.get_check_constraints("events")}
            booking_checks = {ck["name"] for ck in inspector.get_check_constraints("bookings")}
            assert {
                "ck_events_ticket_price_non_negative",
                "ck_events_seats_non_negative",
            }.issubset(event_checks)
            assert {
                "ck_bookings_tickets_positive",
                "ck_bookings_total_price_non_negative",
                "ck_bookings_status_valid",
            }.issubset(booking_checks)

            booking_fks = inspector.get_foreign_keys("bookings")
            event_fk = next(fk for fk in booking_fks if fk["referred_table"] == "events")
            assert event_fk["options"].get("ondelete") == "RESTRICT"
        finally:
            engine.dispose()
