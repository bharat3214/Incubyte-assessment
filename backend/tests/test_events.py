"""
tests/test_events.py — TDD RED phase: failing tests for events CRUD.

Endpoints under test (this file — CRUD only)
--------------------------------------------
POST   /api/events          Create event  (admin only)
PUT    /api/events/{id}     Update event  (admin only)
DELETE /api/events/{id}     Delete event  (admin only)

List + search tests are in Commit 10 (RED).
Booking tests are in Commit 12 (RED).

All tests in this file FAIL until Commit 8 (GREEN).
"""

import pytest
from fastapi.testclient import TestClient

from tests.conftest import make_event_payload


# ---------------------------------------------------------------------------
# POST /api/events — create event
# ---------------------------------------------------------------------------

class TestCreateEvent:
    """Tests for creating a new event."""

    def test_admin_can_create_event_returns_201(
        self, client: TestClient, admin_headers: dict
    ):
        """Admin successfully creates an event → HTTP 201."""
        resp = client.post(
            "/api/events", json=make_event_payload(), headers=admin_headers
        )
        assert resp.status_code == 201

    def test_create_event_response_contains_required_fields(
        self, client: TestClient, admin_headers: dict
    ):
        """Response body includes all required event fields."""
        resp = client.post(
            "/api/events", json=make_event_payload(), headers=admin_headers
        )
        body = resp.json()
        for field in (
            "id", "event_code", "name", "venue", "category",
            "date_time", "ticket_price", "seats_available",
        ):
            assert field in body, f"Missing field: {field}"

    def test_regular_user_cannot_create_event_returns_403(
        self, client: TestClient, auth_headers: dict
    ):
        """Non-admin user gets HTTP 403."""
        resp = client.post(
            "/api/events", json=make_event_payload(), headers=auth_headers
        )
        assert resp.status_code == 403

    def test_unauthenticated_cannot_create_event_returns_403(
        self, client: TestClient
    ):
        """Request without token gets HTTP 403."""
        resp = client.post("/api/events", json=make_event_payload())
        assert resp.status_code == 403

    def test_duplicate_event_code_returns_409(
        self, client: TestClient, admin_headers: dict
    ):
        """Creating two events with the same event_code → HTTP 409."""
        payload = make_event_payload(event_code="DUPE-001")
        client.post("/api/events", json=payload, headers=admin_headers)
        resp = client.post("/api/events", json=payload, headers=admin_headers)
        assert resp.status_code == 409

    def test_missing_required_field_returns_422(
        self, client: TestClient, admin_headers: dict
    ):
        """Payload missing 'name' returns HTTP 422."""
        payload = make_event_payload()
        del payload["name"]
        resp = client.post("/api/events", json=payload, headers=admin_headers)
        assert resp.status_code == 422

    def test_invalid_category_returns_422(
        self, client: TestClient, admin_headers: dict
    ):
        """Category not in the allowed enum returns HTTP 422."""
        resp = client.post(
            "/api/events",
            json=make_event_payload(category="opera"),
            headers=admin_headers,
        )
        assert resp.status_code == 422

    def test_negative_ticket_price_returns_422(
        self, client: TestClient, admin_headers: dict
    ):
        """Ticket price < 0 returns HTTP 422."""
        resp = client.post(
            "/api/events",
            json=make_event_payload(ticket_price=-1),
            headers=admin_headers,
        )
        assert resp.status_code == 422

    def test_negative_seats_returns_422(
        self, client: TestClient, admin_headers: dict
    ):
        """seats_available < 0 returns HTTP 422."""
        resp = client.post(
            "/api/events",
            json=make_event_payload(seats_available=-5),
            headers=admin_headers,
        )
        assert resp.status_code == 422

    def test_created_event_code_is_stored_exactly(
        self, client: TestClient, admin_headers: dict
    ):
        """The event_code in the response matches what was sent."""
        resp = client.post(
            "/api/events",
            json=make_event_payload(event_code="CONF-2026-01"),
            headers=admin_headers,
        )
        assert resp.json()["event_code"] == "CONF-2026-01"


# ---------------------------------------------------------------------------
# PUT /api/events/{id} — update event
# ---------------------------------------------------------------------------

class TestUpdateEvent:
    """Tests for updating an existing event."""

    @pytest.fixture()
    def created_event(self, client: TestClient, admin_headers: dict) -> dict:
        """Create a base event to update."""
        resp = client.post(
            "/api/events", json=make_event_payload(event_code="UPD-001"), headers=admin_headers
        )
        assert resp.status_code == 201
        return resp.json()

    def test_admin_can_update_event_returns_200(
        self, client: TestClient, admin_headers: dict, created_event: dict
    ):
        """Admin can update an existing event → HTTP 200."""
        resp = client.put(
            f"/api/events/{created_event['id']}",
            json={"name": "Updated Name"},
            headers=admin_headers,
        )
        assert resp.status_code == 200

    def test_update_name_is_persisted(
        self, client: TestClient, admin_headers: dict, created_event: dict
    ):
        """Updated name is reflected in the response body."""
        resp = client.put(
            f"/api/events/{created_event['id']}",
            json={"name": "Brand New Name"},
            headers=admin_headers,
        )
        assert resp.json()["name"] == "Brand New Name"

    def test_update_nonexistent_event_returns_404(
        self, client: TestClient, admin_headers: dict
    ):
        """Updating an event that doesn't exist → HTTP 404."""
        resp = client.put(
            "/api/events/00000000-0000-0000-0000-000000000000",
            json={"name": "Ghost"},
            headers=admin_headers,
        )
        assert resp.status_code == 404

    def test_regular_user_cannot_update_event_returns_403(
        self, client: TestClient, auth_headers: dict, created_event: dict
    ):
        """Non-admin gets HTTP 403 on update."""
        resp = client.put(
            f"/api/events/{created_event['id']}",
            json={"name": "Hacked"},
            headers=auth_headers,
        )
        assert resp.status_code == 403

    def test_update_to_duplicate_event_code_returns_409(
        self, client: TestClient, admin_headers: dict, created_event: dict
    ):
        """Updating event_code to one that already exists → HTTP 409."""
        # Create a second event with a different code
        client.post(
            "/api/events",
            json=make_event_payload(event_code="OTHER-001"),
            headers=admin_headers,
        )
        # Try to update first event's code to the second event's code
        resp = client.put(
            f"/api/events/{created_event['id']}",
            json={"event_code": "OTHER-001"},
            headers=admin_headers,
        )
        assert resp.status_code == 409

    def test_update_own_event_code_to_same_value_is_ok(
        self, client: TestClient, admin_headers: dict, created_event: dict
    ):
        """Sending the same event_code back in an update should not 409."""
        resp = client.put(
            f"/api/events/{created_event['id']}",
            json={"event_code": created_event["event_code"]},
            headers=admin_headers,
        )
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# DELETE /api/events/{id} — delete event
# ---------------------------------------------------------------------------

class TestDeleteEvent:
    """Tests for deleting an event."""

    @pytest.fixture()
    def created_event(self, client: TestClient, admin_headers: dict) -> dict:
        """Create a base event to delete."""
        resp = client.post(
            "/api/events", json=make_event_payload(event_code="DEL-001"), headers=admin_headers
        )
        assert resp.status_code == 201
        return resp.json()

    def test_admin_can_delete_event_returns_204(
        self, client: TestClient, admin_headers: dict, created_event: dict
    ):
        """Admin deletes an event → HTTP 204 No Content."""
        resp = client.delete(
            f"/api/events/{created_event['id']}", headers=admin_headers
        )
        assert resp.status_code == 204

    def test_deleted_event_is_gone(
        self, client: TestClient, admin_headers: dict, created_event: dict
    ):
        """After deletion, the event no longer appears in the list."""
        event_id = created_event["id"]
        client.delete(f"/api/events/{event_id}", headers=admin_headers)
        # GET list should not contain the deleted event
        resp = client.get("/api/events", headers=admin_headers)
        ids = [e["id"] for e in resp.json()]
        assert event_id not in ids

    def test_delete_nonexistent_event_returns_404(
        self, client: TestClient, admin_headers: dict
    ):
        """Deleting an event that doesn't exist → HTTP 404."""
        resp = client.delete(
            "/api/events/00000000-0000-0000-0000-000000000000",
            headers=admin_headers,
        )
        assert resp.status_code == 404

    def test_regular_user_cannot_delete_event_returns_403(
        self, client: TestClient, auth_headers: dict, created_event: dict
    ):
        """Non-admin gets HTTP 403 on delete."""
        resp = client.delete(
            f"/api/events/{created_event['id']}", headers=auth_headers
        )
        assert resp.status_code == 403

    def test_unauthenticated_cannot_delete_event_returns_403(
        self, client: TestClient, created_event: dict
    ):
        """Request without token gets HTTP 403 on delete."""
        resp = client.delete(f"/api/events/{created_event['id']}")
        assert resp.status_code == 403
