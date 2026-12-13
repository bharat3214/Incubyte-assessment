"""
api/routes/events.py — Event endpoints.

Routes
------
GET    /api/events            List all upcoming events           (any authenticated user)
GET    /api/events/search     Search/filter events               (any authenticated user)
POST   /api/events            Create a new event                 (admin only)
PUT    /api/events/{id}       Update an event                    (admin only)
DELETE /api/events/{id}       Delete an event                    (admin only)
POST   /api/events/{id}/book  Book tickets                       (any authenticated user)
POST   /api/events/{id}/add-seats  Add seats                     (admin only)

NOTE: /search and /{id}/book and /{id}/add-seats are implemented in
      later commits (11, 13, 17).  Stubs are present to avoid 404s
      in unrelated tests.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.event import EventCreateRequest, EventResponse, EventUpdateRequest
from app.services.event_service import EventService

router = APIRouter()


# ---------------------------------------------------------------------------
# GET /api/events — list upcoming events
# ---------------------------------------------------------------------------

@router.get(
    "",
    response_model=list[EventResponse],
    status_code=status.HTTP_200_OK,
    summary="List all upcoming events",
    responses={
        401: {"description": "Not authenticated."},
    },
)
def list_events(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[EventResponse]:
    """Return all events whose start time is in the future, sorted ascending."""
    return EventService(db).list_upcoming()


# ---------------------------------------------------------------------------
# GET /api/events/search — search events  (implemented in Commit 11)
# ---------------------------------------------------------------------------

@router.get(
    "/search",
    response_model=list[EventResponse],
    status_code=status.HTTP_200_OK,
    summary="Search events",
)
def search_events(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[EventResponse]:
    """Search/filter events. Full implementation added in Commit 11."""
    # Stub: return all upcoming until search is implemented
    return EventService(db).list_upcoming()


# ---------------------------------------------------------------------------
# POST /api/events — create event  (admin only)
# ---------------------------------------------------------------------------

@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new event",
    responses={
        201: {"description": "Event created."},
        403: {"description": "Admin access required."},
        409: {"description": "Event code already in use."},
        422: {"description": "Validation error."},
    },
)
def create_event(
    payload: EventCreateRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> EventResponse:
    """Create a new event. Only admins may call this endpoint."""
    return EventService(db).create_event(payload)


# ---------------------------------------------------------------------------
# PUT /api/events/{event_id} — update event  (admin only)
# ---------------------------------------------------------------------------

@router.put(
    "/{event_id}",
    response_model=EventResponse,
    status_code=status.HTTP_200_OK,
    summary="Update an event",
    responses={
        200: {"description": "Event updated."},
        403: {"description": "Admin access required."},
        404: {"description": "Event not found."},
        409: {"description": "Event code already in use."},
        422: {"description": "Validation error."},
    },
)
def update_event(
    event_id: str,
    payload: EventUpdateRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> EventResponse:
    """Update one or more fields of an existing event. Admin only."""
    return EventService(db).update_event(event_id, payload)


# ---------------------------------------------------------------------------
# DELETE /api/events/{event_id} — delete event  (admin only)
# ---------------------------------------------------------------------------

@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an event",
    responses={
        204: {"description": "Event deleted."},
        403: {"description": "Admin access required."},
        404: {"description": "Event not found."},
    },
)
def delete_event(
    event_id: str,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> None:
    """Hard-delete an event and all its bookings. Admin only."""
    EventService(db).delete_event(event_id)


# ---------------------------------------------------------------------------
# POST /api/events/{event_id}/book — book tickets (implemented in Commit 13)
# ---------------------------------------------------------------------------

@router.post(
    "/{event_id}/book",
    status_code=status.HTTP_201_CREATED,
    summary="Book tickets for an event",
)
def book_event(
    event_id: str,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> dict:
    """Book tickets. Full implementation added in Commit 13."""
    raise NotImplementedError("Booking implemented in Commit 13")


# ---------------------------------------------------------------------------
# POST /api/events/{event_id}/add-seats — add seats (implemented in Commit 17)
# ---------------------------------------------------------------------------

@router.post(
    "/{event_id}/add-seats",
    status_code=status.HTTP_200_OK,
    summary="Add seats to an event",
)
def add_seats(
    event_id: str,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> dict:
    """Add seats. Full implementation added in Commit 17."""
    raise NotImplementedError("Add-seats implemented in Commit 17")
