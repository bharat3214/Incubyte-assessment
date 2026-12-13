"""
api/routes/events.py — Event endpoints.

Implemented routes
------------------
GET    /api/events                  List upcoming events        (authenticated)
GET    /api/events/search           Search/filter events        (authenticated)   [stub → Commit 11]
POST   /api/events                  Create event                (admin)
PUT    /api/events/{id}             Update event                (admin)
DELETE /api/events/{id}             Delete event                (admin)
POST   /api/events/{id}/book        Book tickets                (authenticated)   [stub → Commit 13]
POST   /api/events/{id}/add-seats   Add seats                   (admin)           [stub → Commit 17]
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.event import (
    AddSeatsRequest,
    EventCreateRequest,
    EventResponse,
    EventUpdateRequest,
)
from app.services.event_service import EventService

router = APIRouter()


# ---------------------------------------------------------------------------
# GET /api/events
# ---------------------------------------------------------------------------

@router.get(
    "",
    response_model=list[EventResponse],
    status_code=status.HTTP_200_OK,
    summary="List all upcoming events",
    responses={
        200: {"description": "List of upcoming events (soonest first)."},
        403: {"description": "Not authenticated."},
    },
)
def list_events(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[EventResponse]:
    """Return all events whose ``date_time`` is in the future, sorted ascending."""
    return EventService(db).list_upcoming()


# ---------------------------------------------------------------------------
# GET /api/events/search  (stub — full implementation in Commit 11)
# ---------------------------------------------------------------------------

@router.get(
    "/search",
    response_model=list[EventResponse],
    status_code=status.HTTP_200_OK,
    summary="Search events",
    responses={
        200: {"description": "Filtered list of events."},
        403: {"description": "Not authenticated."},
    },
)
def search_events(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[EventResponse]:
    """
    Search/filter events by name, venue, category, date range, or price range.

    Full query-parameter implementation added in Commit 11.
    Currently returns all upcoming events as a passthrough.
    """
    return EventService(db).list_upcoming()


# ---------------------------------------------------------------------------
# POST /api/events
# ---------------------------------------------------------------------------

@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new event",
    responses={
        201: {"description": "Event created successfully."},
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
    """
    Create a new bookable event.

    - ``event_code`` must be unique across all events.
    - ``category`` must be one of ``concert | conference | sports | theatre``.
    - ``ticket_price`` must be ≥ 0 (free events are allowed).
    - ``seats_available`` must be ≥ 0.

    **Admin only.**
    """
    return EventService(db).create_event(payload)


# ---------------------------------------------------------------------------
# PUT /api/events/{event_id}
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
    """
    Partially update an existing event.

    Supply only the fields you want to change. Omitted fields retain
    their current values.

    **Admin only.**
    """
    return EventService(db).update_event(event_id, payload)


# ---------------------------------------------------------------------------
# DELETE /api/events/{event_id}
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
    """
    Hard-delete an event and cascade-delete all associated bookings.

    **Admin only.**
    """
    EventService(db).delete_event(event_id)


# ---------------------------------------------------------------------------
# POST /api/events/{event_id}/book  (stub — full implementation in Commit 13)
# ---------------------------------------------------------------------------

@router.post(
    "/{event_id}/book",
    status_code=status.HTTP_201_CREATED,
    summary="Book tickets for an event",
    responses={
        201: {"description": "Booking confirmed."},
        400: {"description": "Event is in the past or sold out."},
        403: {"description": "Not authenticated."},
        404: {"description": "Event not found."},
        422: {"description": "Validation error."},
    },
)
def book_event(
    event_id: str,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> dict:
    """
    Book one or more tickets for an event.

    Full implementation (business-rule enforcement + row-level lock)
    added in Commit 13.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Booking endpoint not yet implemented.",
    )


# ---------------------------------------------------------------------------
# POST /api/events/{event_id}/add-seats  (stub — full implementation in Commit 17)
# ---------------------------------------------------------------------------

@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse,
    status_code=status.HTTP_200_OK,
    summary="Add seats to an event",
    responses={
        200: {"description": "Seats added."},
        403: {"description": "Admin access required."},
        404: {"description": "Event not found."},
        422: {"description": "Validation error."},
    },
)
def add_seats(
    event_id: str,
    payload: AddSeatsRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> EventResponse:
    """
    Increase the number of available seats for an event.

    ``seats`` must be ≥ 1.

    Full implementation added in Commit 17.
    **Admin only.**
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Add-seats endpoint not yet implemented.",
    )
