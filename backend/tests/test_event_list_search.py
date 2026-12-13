"""
tests/test_event_list_search.py — TDD RED phase: failing tests for
GET /api/events and GET /api/events/search.

Tests in this file will FAIL until Commit 11 (GREEN) implements
full query-parameter filtering in the search endpoint.
"""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from tests.conftest import make_event_payload


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _create(client, headers, **overrides):
    """Shorthand: create an event and assert 201."""
    resp = client.post("/api/events", json=make_event_payload(**overrides), headers=headers)
    assert resp.status_code == 201, resp.text
    return resp.json()


def _future(days: int = 30) -> str:
    """Return an ISO-8601 UTC datetime string *days* from now."""
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def _past(days: int = 1) -> str:
    """Return an ISO-8601 UTC datetime string *days* in the past."""
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


# ---------------------------------------------------------------------------
# GET /api/events — list upcoming
# ---------------------------------------------------------------------------

class TestListEvents:
    """Tests for GET /api/events."""

    def test_list_returns_200(self, client: TestClient, auth_headers: dict):
        """Authenticated request returns HTTP 200."""
        resp = client.get("/api/events", headers=auth_headers)
        assert resp.status_code == 200

    def test_list_returns_list(self, client: TestClient, auth_headers: dict):
        """Response body is a JSON array."""
        resp = client.get("/api/events", headers=auth_headers)
        assert isinstance(resp.json(), list)

    def test_list_includes_future_events(
        self, client: TestClient, auth_headers: dict, admin_headers: dict
    ):
        """A newly created future event appears in the list."""
        event = _create(client, admin_headers, event_code="LST-001")
        ids = [e["id"] for e in client.get("/api/events", headers=auth_headers).json()]
        assert event["id"] in ids

    def test_list_excludes_past_events(
        self, client: TestClient, auth_headers: dict, admin_headers: dict
    ):
        """Events whose date_time has passed do NOT appear in the list."""
        past_event = _create(
            client, admin_headers,
            event_code="PAST-001",
            date_time=_past(2),
        )
        ids = [e["id"] for e in client.get("/api/events", headers=auth_headers).json()]
        assert past_event["id"] not in ids

    def test_list_ordered_by_date_ascending(
        self, client: TestClient, auth_headers: dict, admin_headers: dict
    ):
        """Events are returned soonest first."""
        _create(client, admin_headers, event_code="ORD-LATE", date_time=_future(60))
        _create(client, admin_headers, event_code="ORD-SOON", date_time=_future(5))
        events = client.get("/api/events", headers=auth_headers).json()
        # filter to just our two events
        our = [e for e in events if e["event_code"] in ("ORD-LATE", "ORD-SOON")]
        assert len(our) == 2
        assert our[0]["event_code"] == "ORD-SOON"
        assert our[1]["event_code"] == "ORD-LATE"

    def test_list_requires_auth(self, client: TestClient):
        """Unauthenticated request returns 403."""
        resp = client.get("/api/events")
        assert resp.status_code == 403

    def test_list_response_has_required_fields(
        self, client: TestClient, auth_headers: dict, admin_headers: dict
    ):
        """Each event in the list has all required fields."""
        _create(client, admin_headers, event_code="FLD-001")
        events = client.get("/api/events", headers=auth_headers).json()
        our = next(e for e in events if e["event_code"] == "FLD-001")
        for field in ("id", "event_code", "name", "venue", "category",
                      "date_time", "ticket_price", "seats_available"):
            assert field in our, f"Missing: {field}"


# ---------------------------------------------------------------------------
# GET /api/events/search — search / filter
# ---------------------------------------------------------------------------

class TestSearchEvents:
    """Tests for GET /api/events/search."""

    @pytest.fixture(autouse=True)
    def _seed_events(self, client: TestClient, admin_headers: dict):
        """Create a small set of known events before each search test."""
        _create(client, admin_headers,
                event_code="SRCH-C1", name="Rock Concert Alpha",
                venue="Stadium A", category="concert",
                date_time=_future(10), ticket_price=50.00)
        _create(client, admin_headers,
                event_code="SRCH-C2", name="Jazz Concert Beta",
                venue="Club B", category="concert",
                date_time=_future(20), ticket_price=30.00)
        _create(client, admin_headers,
                event_code="SRCH-CF", name="Tech Conference",
                venue="Convention Center", category="conference",
                date_time=_future(40), ticket_price=200.00)
        _create(client, admin_headers,
                event_code="SRCH-SP", name="Football Match",
                venue="Sports Arena", category="sports",
                date_time=_future(15), ticket_price=75.00)

    def test_search_no_params_returns_all_upcoming(
        self, client: TestClient, auth_headers: dict
    ):
        """With no filters, /search returns all upcoming events."""
        resp = client.get("/api/events/search", headers=auth_headers)
        assert resp.status_code == 200
        codes = {e["event_code"] for e in resp.json()}
        assert {"SRCH-C1", "SRCH-C2", "SRCH-CF", "SRCH-SP"}.issubset(codes)

    def test_search_by_name_partial_match(
        self, client: TestClient, auth_headers: dict
    ):
        """Filtering by name returns events whose name contains the query string."""
        resp = client.get("/api/events/search?name=Concert", headers=auth_headers)
        assert resp.status_code == 200
        results = resp.json()
        codes = {e["event_code"] for e in results}
        assert "SRCH-C1" in codes
        assert "SRCH-C2" in codes
        # Conference and Sports should not appear (unless their name contains 'Concert')
        assert "SRCH-SP" not in codes

    def test_search_by_venue_partial_match(
        self, client: TestClient, auth_headers: dict
    ):
        """Filtering by venue returns events whose venue contains the query."""
        resp = client.get("/api/events/search?venue=Stadium", headers=auth_headers)
        results = resp.json()
        codes = {e["event_code"] for e in results}
        assert "SRCH-C1" in codes
        assert "SRCH-CF" not in codes

    def test_search_by_category(
        self, client: TestClient, auth_headers: dict
    ):
        """Filtering by category returns only events of that category."""
        resp = client.get("/api/events/search?category=conference", headers=auth_headers)
        results = resp.json()
        assert all(e["category"] == "conference" for e in results)
        codes = {e["event_code"] for e in results}
        assert "SRCH-CF" in codes
        assert "SRCH-C1" not in codes

    def test_search_by_min_price(
        self, client: TestClient, auth_headers: dict
    ):
        """Filtering by min_price returns events with ticket_price >= min_price."""
        resp = client.get("/api/events/search?min_price=70", headers=auth_headers)
        results = resp.json()
        for e in results:
            assert float(e["ticket_price"]) >= 70
        codes = {e["event_code"] for e in results}
        assert "SRCH-SP" in codes   # 75.00
        assert "SRCH-CF" in codes   # 200.00
        assert "SRCH-C2" not in codes  # 30.00

    def test_search_by_max_price(
        self, client: TestClient, auth_headers: dict
    ):
        """Filtering by max_price returns events with ticket_price <= max_price."""
        resp = client.get("/api/events/search?max_price=50", headers=auth_headers)
        results = resp.json()
        for e in results:
            assert float(e["ticket_price"]) <= 50
        codes = {e["event_code"] for e in results}
        assert "SRCH-C1" in codes   # 50.00
        assert "SRCH-C2" in codes   # 30.00
        assert "SRCH-CF" not in codes  # 200.00

    def test_search_by_date_from(
        self, client: TestClient, auth_headers: dict
    ):
        """Filtering by date_from returns events on or after that date."""
        cutoff = _future(35)
        resp = client.get(f"/api/events/search?date_from={cutoff}", headers=auth_headers)
        results = resp.json()
        codes = {e["event_code"] for e in results}
        assert "SRCH-CF" in codes   # +40 days
        assert "SRCH-C1" not in codes  # +10 days

    def test_search_by_date_to(
        self, client: TestClient, auth_headers: dict
    ):
        """Filtering by date_to returns events on or before that date."""
        cutoff = _future(12)
        resp = client.get(f"/api/events/search?date_to={cutoff}", headers=auth_headers)
        results = resp.json()
        codes = {e["event_code"] for e in results}
        assert "SRCH-C1" in codes    # +10 days
        assert "SRCH-CF" not in codes  # +40 days

    def test_search_combined_filters(
        self, client: TestClient, auth_headers: dict
    ):
        """Multiple filters are ANDed together."""
        resp = client.get(
            "/api/events/search?category=concert&max_price=40",
            headers=auth_headers,
        )
        results = resp.json()
        codes = {e["event_code"] for e in results}
        assert "SRCH-C2" in codes    # concert, 30.00
        assert "SRCH-C1" not in codes  # concert but 50.00
        assert "SRCH-SP" not in codes  # wrong category

    def test_search_no_match_returns_empty_list(
        self, client: TestClient, auth_headers: dict
    ):
        """A search that matches nothing returns an empty list (not 404)."""
        resp = client.get(
            "/api/events/search?name=ZZZNOMATCH", headers=auth_headers
        )
        assert resp.status_code == 200
        assert resp.json() == []

    def test_search_requires_auth(self, client: TestClient):
        """Unauthenticated request to /search returns 403."""
        resp = client.get("/api/events/search")
        assert resp.status_code == 403

    def test_search_invalid_category_returns_422(
        self, client: TestClient, auth_headers: dict
    ):
        """Passing an invalid category value returns 422."""
        resp = client.get(
            "/api/events/search?category=opera", headers=auth_headers
        )
        assert resp.status_code == 422
