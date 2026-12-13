"""
tests/test_bookings.py — TDD RED phase: booking, cancellation, and
GET /bookings/me tests.

Endpoints under test
--------------------
POST /api/events/{id}/book        — book tickets
POST /api/bookings/{id}/cancel    — cancel a booking
GET  /api/bookings/me             — list my bookings
POST /api/events/{id}/add-seats   — add seats (admin)

All tests in this file FAIL until Commits 13–19 implement the endpoints.
"""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from tests.conftest import make_event_payload


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _future(days=30):
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()

def _past(days=1):
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()

def _create_event(client, admin_headers, **overrides):
    r = client.post("/api/events", json=make_event_payload(**overrides), headers=admin_headers)
    assert r.status_code == 201, r.text
    return r.json()

def _book(client, auth_headers, event_id, tickets=1):
    return client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=auth_headers,
    )


# ===========================================================================
# POST /api/events/{id}/book
# ===========================================================================

class TestBookTickets:

    def test_book_returns_201(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-001", seats_available=10)
        resp = _book(client, auth_headers, event["id"], tickets=2)
        assert resp.status_code == 201

    def test_book_response_has_required_fields(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-002", seats_available=10)
        body = _book(client, auth_headers, event["id"], tickets=1).json()
        for field in ("id", "event_id", "tickets", "total_price", "booked_at", "status"):
            assert field in body, f"Missing field: {field}"

    def test_book_status_is_confirmed(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-003", seats_available=10)
        body = _book(client, auth_headers, event["id"], tickets=1).json()
        assert body["status"] == "confirmed"

    def test_book_decrements_seats(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-004",
                               seats_available=10, ticket_price=50.0)
        _book(client, auth_headers, event["id"], tickets=3)
        events = client.get("/api/events", headers=auth_headers).json()
        updated = next(e for e in events if e["id"] == event["id"])
        assert updated["seats_available"] == 7

    def test_book_total_price_is_price_times_tickets(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-005",
                               seats_available=10, ticket_price=25.0)
        body = _book(client, auth_headers, event["id"], tickets=4).json()
        assert float(body["total_price"]) == 100.0

    def test_book_zero_tickets_returns_422(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-006", seats_available=10)
        resp = _book(client, auth_headers, event["id"], tickets=0)
        assert resp.status_code == 422

    def test_book_negative_tickets_returns_422(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-007", seats_available=10)
        resp = _book(client, auth_headers, event["id"], tickets=-1)
        assert resp.status_code == 422

    def test_book_exceeds_seats_returns_400(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-008", seats_available=3)
        resp = _book(client, auth_headers, event["id"], tickets=5)
        assert resp.status_code == 400

    def test_book_exceeds_seats_does_not_change_seats(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-009", seats_available=3)
        _book(client, auth_headers, event["id"], tickets=5)
        events = client.get("/api/events", headers=auth_headers).json()
        updated = next((e for e in events if e["id"] == event["id"]), None)
        if updated:
            assert updated["seats_available"] == 3

    def test_book_past_event_returns_400(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-010",
                               seats_available=10, date_time=_past(2))
        resp = _book(client, auth_headers, event["id"], tickets=1)
        assert resp.status_code == 400

    def test_book_nonexistent_event_returns_404(self, client, auth_headers):
        resp = _book(client, auth_headers, "00000000-0000-0000-0000-000000000000", tickets=1)
        assert resp.status_code == 404

    def test_book_requires_auth(self, client, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-011", seats_available=10)
        resp = client.post(f"/api/events/{event['id']}/book", json={"tickets": 1})
        assert resp.status_code == 403

    def test_book_sold_out_returns_400(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="BK-012", seats_available=1)
        _book(client, auth_headers, event["id"], tickets=1)
        resp = _book(client, auth_headers, event["id"], tickets=1)
        assert resp.status_code == 400


# ===========================================================================
# POST /api/bookings/{id}/cancel
# ===========================================================================

class TestCancelBooking:

    @pytest.fixture()
    def booking(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="CANCEL-01",
                               seats_available=10, ticket_price=20.0)
        resp = _book(client, auth_headers, event["id"], tickets=2)
        assert resp.status_code == 201, resp.text
        return resp.json()

    def test_cancel_returns_200(self, client, auth_headers, booking):
        resp = client.post(f"/api/bookings/{booking['id']}/cancel", headers=auth_headers)
        assert resp.status_code == 200

    def test_cancel_status_becomes_cancelled(self, client, auth_headers, booking):
        resp = client.post(f"/api/bookings/{booking['id']}/cancel", headers=auth_headers)
        assert resp.json()["status"] == "cancelled"

    def test_cancel_returns_seats(self, client, auth_headers, admin_headers, booking):
        event_id = booking["event_id"]
        client.post(f"/api/bookings/{booking['id']}/cancel", headers=auth_headers)
        events = client.get("/api/events", headers=auth_headers).json()
        updated = next(e for e in events if e["id"] == event_id)
        assert updated["seats_available"] == 10

    def test_cancel_twice_returns_409(self, client, auth_headers, booking):
        client.post(f"/api/bookings/{booking['id']}/cancel", headers=auth_headers)
        resp = client.post(f"/api/bookings/{booking['id']}/cancel", headers=auth_headers)
        assert resp.status_code == 409

    def test_cancel_by_other_user_returns_403(self, client, booking, registered_admin, admin_token):
        other_headers = {"Authorization": f"Bearer {admin_token}"}
        resp = client.post(f"/api/bookings/{booking['id']}/cancel", headers=other_headers)
        assert resp.status_code == 403

    def test_cancel_nonexistent_booking_returns_404(self, client, auth_headers):
        resp = client.post(
            "/api/bookings/00000000-0000-0000-0000-000000000000/cancel",
            headers=auth_headers,
        )
        assert resp.status_code == 404

    def test_cancel_past_event_booking_returns_400(self, client, auth_headers, admin_headers, db_session):
        """Cannot cancel a booking after the event has started."""
        from app.models.event import Event
        event = _create_event(client, admin_headers, event_code="CANCEL-PAST",
                               seats_available=10, ticket_price=10.0)
        resp = _book(client, auth_headers, event["id"], tickets=1)
        assert resp.status_code == 201
        booking_id = resp.json()["id"]
        # Move event to the past directly in DB
        ev = db_session.get(Event, event["id"])
        ev.date_time = datetime.now(timezone.utc) - timedelta(hours=1)
        db_session.flush()
        cancel_resp = client.post(f"/api/bookings/{booking_id}/cancel", headers=auth_headers)
        assert cancel_resp.status_code == 400


# ===========================================================================
# GET /api/bookings/me
# ===========================================================================

class TestMyBookings:

    def test_my_bookings_returns_200(self, client, auth_headers):
        resp = client.get("/api/bookings/me", headers=auth_headers)
        assert resp.status_code == 200

    def test_my_bookings_returns_list(self, client, auth_headers):
        resp = client.get("/api/bookings/me", headers=auth_headers)
        assert isinstance(resp.json(), list)

    def test_my_bookings_includes_own_booking(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="ME-001", seats_available=10)
        booking = _book(client, auth_headers, event["id"], tickets=1).json()
        resp = client.get("/api/bookings/me", headers=auth_headers)
        ids = [b["id"] for b in resp.json()]
        assert booking["id"] in ids

    def test_my_bookings_excludes_other_users_bookings(
        self, client, auth_headers, admin_headers, admin_token
    ):
        event = _create_event(client, admin_headers, event_code="ME-002", seats_available=10)
        admin_headers2 = {"Authorization": f"Bearer {admin_token}"}
        other_booking = _book(client, admin_headers2, event["id"], tickets=1).json()
        resp = client.get("/api/bookings/me", headers=auth_headers)
        ids = [b["id"] for b in resp.json()]
        assert other_booking["id"] not in ids

    def test_my_bookings_requires_auth(self, client):
        resp = client.get("/api/bookings/me")
        assert resp.status_code == 403


# ===========================================================================
# POST /api/events/{id}/add-seats
# ===========================================================================

class TestAddSeats:

    def test_add_seats_returns_200(self, client, admin_headers):
        event = _create_event(client, admin_headers, event_code="SEAT-001", seats_available=10)
        resp = client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 50},
            headers=admin_headers,
        )
        assert resp.status_code == 200

    def test_add_seats_increments_correctly(self, client, admin_headers, auth_headers):
        event = _create_event(client, admin_headers, event_code="SEAT-002", seats_available=10)
        client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 50},
            headers=admin_headers,
        )
        events = client.get("/api/events", headers=auth_headers).json()
        updated = next(e for e in events if e["id"] == event["id"])
        assert updated["seats_available"] == 60

    def test_add_seats_zero_returns_422(self, client, admin_headers):
        event = _create_event(client, admin_headers, event_code="SEAT-003", seats_available=10)
        resp = client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 0},
            headers=admin_headers,
        )
        assert resp.status_code == 422

    def test_add_seats_requires_admin(self, client, auth_headers, admin_headers):
        event = _create_event(client, admin_headers, event_code="SEAT-004", seats_available=10)
        resp = client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 10},
            headers=auth_headers,
        )
        assert resp.status_code == 403

    def test_add_seats_nonexistent_event_returns_404(self, client, admin_headers):
        resp = client.post(
            "/api/events/00000000-0000-0000-0000-000000000000/add-seats",
            json={"seats": 10},
            headers=admin_headers,
        )
        assert resp.status_code == 404
