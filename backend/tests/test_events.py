from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient


def _future_iso(days: int = 10) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def _past_iso(days: int = 2) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def _sample_event_payload(**overrides) -> dict:
    payload = {
        "event_code": "CONF-2027-01",
        "name": "FastAPI Global Summit",
        "venue": "Bengaluru Convention Center",
        "category": "conference",
        "date_time": _future_iso(15),
        "ticket_price": 1499.0,
        "seats_available": 120,
    }
    payload.update(overrides)
    return payload


class TestEventsAuthorization:
    """Tests for authentication and admin authorization on /api/events."""

    def test_list_events_requires_authentication(self, client: TestClient) -> None:
        response = client.get("/api/events")
        assert response.status_code == 401

    def test_search_events_requires_authentication(self, client: TestClient) -> None:
        response = client.get("/api/events/search?name=Summit")
        assert response.status_code == 401

    def test_create_event_forbidden_for_regular_user(
        self, client: TestClient, user_headers: dict[str, str]
    ) -> None:
        response = client.post(
            "/api/events",
            json=_sample_event_payload(),
            headers=user_headers,
        )
        assert response.status_code == 403

    def test_update_event_forbidden_for_regular_user(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        created = client.post(
            "/api/events",
            json=_sample_event_payload(),
            headers=admin_headers,
        ).json()

        response = client.put(
            f"/api/events/{created['id']}",
            json={"name": "Unauthorized Rename"},
            headers=user_headers,
        )
        assert response.status_code == 403

    def test_delete_event_forbidden_for_regular_user(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        created = client.post(
            "/api/events",
            json=_sample_event_payload(),
            headers=admin_headers,
        ).json()

        response = client.delete(
            f"/api/events/{created['id']}",
            headers=user_headers,
        )
        assert response.status_code == 403


class TestEventsCrudAndRules:
    """Tests for admin CRUD operations and unique event code rules."""

    def test_admin_create_event_success(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        payload = _sample_event_payload()
        response = client.post("/api/events", json=payload, headers=admin_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["event_code"] == "CONF-2027-01"
        assert data["name"] == "FastAPI Global Summit"
        assert data["venue"] == "Bengaluru Convention Center"
        assert data["category"] == "conference"
        assert data["ticket_price"] == 1499.0
        assert data["seats_available"] == 120
        assert "id" in data

    def test_duplicate_event_code_on_create_rejected(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        first = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="ROCK-101"),
            headers=admin_headers,
        )
        assert first.status_code == 201

        duplicate = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="rock-101", name="Another Show"),
            headers=admin_headers,
        )
        assert duplicate.status_code == 409
        assert "event code" in duplicate.json()["detail"].lower()

    def test_list_events_returns_only_upcoming_sorted(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        client.post(
            "/api/events",
            json=_sample_event_payload(
                event_code="PAST-01",
                name="Past Concert",
                date_time=_past_iso(3),
            ),
            headers=admin_headers,
        )
        client.post(
            "/api/events",
            json=_sample_event_payload(
                event_code="FUT-20",
                name="Later Event",
                date_time=_future_iso(20),
            ),
            headers=admin_headers,
        )
        client.post(
            "/api/events",
            json=_sample_event_payload(
                event_code="FUT-05",
                name="Soon Event",
                date_time=_future_iso(5),
            ),
            headers=admin_headers,
        )

        response = client.get("/api/events", headers=user_headers)
        assert response.status_code == 200
        events = response.json()
        codes = [ev["event_code"] for ev in events]
        assert codes == ["FUT-05", "FUT-20"]

    def test_update_event_success_including_same_code(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        created = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="UPD-01"),
            headers=admin_headers,
        ).json()

        response = client.put(
            f"/api/events/{created['id']}",
            json={
                "event_code": "UPD-01",
                "name": "Updated Summit Name",
                "ticket_price": 1999.0,
            },
            headers=admin_headers,
        )
        assert response.status_code == 200
        updated = response.json()
        assert updated["name"] == "Updated Summit Name"
        assert updated["ticket_price"] == 1999.0
        assert updated["event_code"] == "UPD-01"

    def test_update_event_with_another_events_code_rejected(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        client.post(
            "/api/events",
            json=_sample_event_payload(event_code="CODE-A"),
            headers=admin_headers,
        )
        event_b = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="CODE-B", name="Event B"),
            headers=admin_headers,
        ).json()

        response = client.put(
            f"/api/events/{event_b['id']}",
            json={"event_code": "CODE-A"},
            headers=admin_headers,
        )
        assert response.status_code == 409
        assert "event code" in response.json()["detail"].lower()

    def test_delete_event_success_and_missing_returns_404(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        created = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="DEL-01"),
            headers=admin_headers,
        ).json()

        delete_resp = client.delete(f"/api/events/{created['id']}", headers=admin_headers)
        assert delete_resp.status_code == 204

        listed = client.get("/api/events", headers=user_headers).json()
        assert all(ev["id"] != created["id"] for ev in listed)

        missing_resp = client.delete("/api/events/99999", headers=admin_headers)
        assert missing_resp.status_code == 404

    def test_invalid_event_price_or_seats_rejected(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        bad_price = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="BAD-1", ticket_price=-10),
            headers=admin_headers,
        )
        assert bad_price.status_code == 422

        bad_seats = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="BAD-2", seats_available=-5),
            headers=admin_headers,
        )
        assert bad_seats.status_code == 422

        bool_seats = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="BAD-3", seats_available=True),
            headers=admin_headers,
        )
        assert bool_seats.status_code == 422

        float_seats = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="BAD-4", seats_available=12.5),
            headers=admin_headers,
        )
        assert float_seats.status_code == 422

        whitespace_name = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="BAD-5", name="   "),
            headers=admin_headers,
        )
        assert whitespace_name.status_code == 422

        non_finite_price = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="BAD-6", ticket_price="NaN"),
            headers=admin_headers,
        )
        assert non_finite_price.status_code == 422

    def test_update_event_rejects_explicit_null_values_without_mutating_record(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        created = client.post(
            "/api/events",
            json=_sample_event_payload(event_code="NULL-GUARD", name="Original Name"),
            headers=admin_headers,
        ).json()

        for field in [
            "event_code",
            "name",
            "venue",
            "category",
            "date_time",
            "ticket_price",
            "seats_available",
        ]:
            resp = client.put(
                f"/api/events/{created['id']}",
                json={field: None},
                headers=admin_headers,
            )
            assert resp.status_code == 422, f"Expected 422 for null {field}, got {resp.status_code}"

        # Record must remain intact after rejected updates
        events = client.get("/api/events", headers=user_headers).json()
        matched = next(ev for ev in events if ev["id"] == created["id"])
        assert matched["name"] == "Original Name"
        assert matched["event_code"] == "NULL-GUARD"


class TestEventSearch:
    """Tests for GET /api/events/search."""

    def test_search_by_name_venue_category_price_and_date_range(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        user_headers: dict[str, str],
    ) -> None:
        client.post(
            "/api/events",
            json=_sample_event_payload(
                event_code="CON-1",
                name="Midnight Rock Live",
                venue="Mumbai Arena",
                category="concert",
                date_time=_future_iso(5),
                ticket_price=2500.0,
            ),
            headers=admin_headers,
        )
        client.post(
            "/api/events",
            json=_sample_event_payload(
                event_code="SPT-1",
                name="Premier Cricket Final",
                venue="Delhi Stadium",
                category="sports",
                date_time=_future_iso(12),
                ticket_price=1200.0,
            ),
            headers=admin_headers,
        )
        client.post(
            "/api/events",
            json=_sample_event_payload(
                event_code="THT-1",
                name="Classical Theatre Night",
                venue="Mumbai Opera House",
                category="theatre",
                date_time=_future_iso(30),
                ticket_price=800.0,
            ),
            headers=admin_headers,
        )

        by_name = client.get("/api/events/search?name=rock", headers=user_headers)
        assert by_name.status_code == 200
        assert [e["event_code"] for e in by_name.json()] == ["CON-1"]

        by_venue = client.get("/api/events/search?venue=mumbai", headers=user_headers)
        assert by_venue.status_code == 200
        assert {e["event_code"] for e in by_venue.json()} == {"CON-1", "THT-1"}

        by_category = client.get("/api/events/search?category=sports", headers=user_headers)
        assert by_category.status_code == 200
        assert [e["event_code"] for e in by_category.json()] == ["SPT-1"]

        by_price = client.get(
            "/api/events/search?min_price=1000&max_price=2000",
            headers=user_headers,
        )
        assert by_price.status_code == 200
        assert [e["event_code"] for e in by_price.json()] == ["SPT-1"]

        start = (datetime.now(timezone.utc) + timedelta(days=4)).isoformat()
        end = (datetime.now(timezone.utc) + timedelta(days=15)).isoformat()
        by_date = client.get(
            "/api/events/search",
            params={"start_date": start, "end_date": end},
            headers=user_headers,
        )
        assert by_date.status_code == 200
        assert [e["event_code"] for e in by_date.json()] == ["CON-1", "SPT-1"]

    def test_search_rejects_invalid_price_and_date_ranges(
        self, client: TestClient, user_headers: dict[str, str]
    ) -> None:
        bad_price = client.get(
            "/api/events/search",
            params={"min_price": 2000, "max_price": 500},
            headers=user_headers,
        )
        assert bad_price.status_code == 400
        assert "price" in bad_price.json()["detail"].lower()

        start = (datetime.now(timezone.utc) + timedelta(days=20)).isoformat()
        end = (datetime.now(timezone.utc) + timedelta(days=5)).isoformat()
        bad_date = client.get(
            "/api/events/search",
            params={"start_date": start, "end_date": end},
            headers=user_headers,
        )
        assert bad_date.status_code == 400
        assert "date" in bad_date.json()["detail"].lower()

    def test_search_rejects_non_finite_price_parameters(
        self, client: TestClient, user_headers: dict[str, str]
    ) -> None:
        for param, bad_val in [
            ("min_price", "nan"),
            ("max_price", "nan"),
            ("min_price", "inf"),
            ("max_price", "inf"),
            ("min_price", "-inf"),
        ]:
            resp = client.get(
                "/api/events/search",
                params={param: bad_val},
                headers=user_headers,
            )
            assert resp.status_code in (400, 422), (
                f"Expected 400/422 for {param}={bad_val}, got {resp.status_code}"
            )
