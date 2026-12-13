"""
api/routes/events.py — Event endpoints.

Routes
------
GET    /api/events                  List upcoming events        (authenticated)
GET    /api/events/search           Search/filter events        (authenticated)
POST   /api/events                  Create event                (admin)
PUT    /api/events/{id}             Update event                (admin)
DELETE /api/events/{id}             Delete event                (admin)
POST   /api/events/{id}/book        Book tickets                (authenticated)
POST   /api/events/{id}/add-seats   Add seats                   (admin)
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.booking import BookingResponse, BookTicketsRequest
from app.schemas.event import (
    AddSeatsRequest,
    EventCategory,
    EventCreateRequest,
    EventResponse,
    EventUpdateRequest,
)
from app.services.booking_service import BookingService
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
)
def list_events(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[EventResponse]:
    """Return all events whose date_time is in the future, sorted ascending."""
    return EventService(db).list_upcoming()


# ---------------------------------------------------------------------------
# GET /api/events/search
# ---------------------------------------------------------------------------

@router.get(
    "/search",
    response_model=list[EventResponse],
    status_code=status.HTTP_200_OK,
    summary="Search / filter events",
)
def search_events(
    name: Optional[str] = Query(None, description="Partial name match (case-insensitive)."),
    venue: Optional[str] = Query(None, description="Partial venue match (case-insensitive)."),
    category: Optional[EventCategory] = Query(None, description="Exact category match."),
    date_from: Optional[datetime] = Query(None, description="Events on or after this datetime (ISO-8601)."),
    date_to: Optional[datetime] = Query(None, description="Events on or before this datetime (ISO-8601)."),
    min_price: Optional[Decimal] = Query(None, ge=0, description="Minimum ticket price."),
    max_price: Optional[Decimal] = Query(None, ge=0, description="Maximum ticket price."),
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[EventResponse]:
    """
    Search upcoming events using any combination of filters.

    All filters are ANDed. Omitted filters are ignored.
    Returns an empty list (not 404) when nothing matches.
    """
    return EventService(db).search_events(
        name=name,
        venue=venue,
        category=category,
        date_from=date_from,
        date_to=date_to,
        min_price=min_price,
        max_price=max_price,
    )


# ---------------------------------------------------------------------------
# POST /api/events
# ---------------------------------------------------------------------------

@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new event",
)
def create_event(
    payload: EventCreateRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> EventResponse:
    """Create a new bookable event. **Admin only.**"""
    return EventService(db).create_event(payload)


# ---------------------------------------------------------------------------
# PUT /api/events/{event_id}
# ---------------------------------------------------------------------------

@router.put(
    "/{event_id}",
    response_model=EventResponse,
    status_code=status.HTTP_200_OK,
    summary="Update an event",
)
def update_event(
    event_id: str,
    payload: EventUpdateRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> EventResponse:
    """Partially update an existing event. **Admin only.**"""
    return EventService(db).update_event(event_id, payload)


# ---------------------------------------------------------------------------
# DELETE /api/events/{event_id}
# ---------------------------------------------------------------------------

@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an event",
)
def delete_event(
    event_id: str,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> None:
    """Hard-delete an event and all its bookings. **Admin only.**"""
    EventService(db).delete_event(event_id)


# ---------------------------------------------------------------------------
# POST /api/events/{event_id}/book
# ---------------------------------------------------------------------------

@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Book tickets for an event",
)
def book_event(
    event_id: str,
    payload: BookTicketsRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BookingResponse:
    """Book tickets for a future event. Prevents overbooking via row-level lock."""
    return BookingService(db).book_tickets(event_id, payload, current_user)


# ---------------------------------------------------------------------------
# POST /api/events/{event_id}/add-seats
# ---------------------------------------------------------------------------

@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse,
    status_code=status.HTTP_200_OK,
    summary="Add seats to an event",
)
def add_seats(
    event_id: str,
    payload: AddSeatsRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> EventResponse:
    """Increase the number of available seats for an event. **Admin only.**"""
    return EventService(db).add_seats(event_id, payload.seats)
