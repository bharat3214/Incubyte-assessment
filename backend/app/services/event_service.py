"""
services/event_service.py — Business logic for events.

Responsibilities
----------------
- Enforce unique ``event_code`` on create and update.
- Enforce ``seats_available >= 0`` on add-seats.
- Delegate all DB operations to ``EventRepository``.
- Return typed Pydantic response objects — never raw ORM instances.

The service holds all business rules.  Routers delegate here and only
handle HTTP concerns (parsing, status codes).
"""

from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.event import Event
from app.repositories.event_repository import EventRepository
from app.schemas.event import (
    EventCreateRequest,
    EventResponse,
    EventUpdateRequest,
)

# ---------------------------------------------------------------------------
# Reusable exception builders
# ---------------------------------------------------------------------------

def _not_found() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Event not found.",
    )


def _duplicate_code(event_code: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=f"Event code '{event_code}' is already in use.",
    )


class EventService:
    """Handles event CRUD, listing, and seat management."""

    def __init__(self, db: Session) -> None:
        self._repo = EventRepository(db)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _get_or_404(self, event_id: str) -> Event:
        """
        Return the event with *event_id* or raise HTTP 404.

        Centralising this check ensures the same error message and status
        code are used everywhere.
        """
        event = self._repo.get_by_id(event_id)
        if event is None:
            raise _not_found()
        return event

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------

    def create_event(self, payload: EventCreateRequest) -> EventResponse:
        """
        Create a new event.

        Parameters
        ----------
        payload:
            Validated creation data.

        Returns
        -------
        EventResponse
            The newly created event.

        Raises
        ------
        HTTPException (409)
            If the ``event_code`` is already taken by another event.
        """
        if self._repo.code_exists(payload.event_code):
            raise _duplicate_code(payload.event_code)

        event = self._repo.create(
            event_code=payload.event_code,
            name=payload.name,
            venue=payload.venue,
            category=payload.category,
            date_time=payload.date_time,
            ticket_price=payload.ticket_price,
            seats_available=payload.seats_available,
        )
        return EventResponse.model_validate(event)

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def list_upcoming(self) -> list[EventResponse]:
        """
        Return all upcoming events, ordered by start time ascending.

        ``upcoming`` means ``date_time > now(UTC)``.
        """
        return [EventResponse.model_validate(e) for e in self._repo.list_upcoming()]

    def get_event(self, event_id: str) -> EventResponse:
        """
        Return a single event by id.

        Raises
        ------
        HTTPException (404)  if the event does not exist.
        """
        return EventResponse.model_validate(self._get_or_404(event_id))

    def search_events(
        self,
        *,
        name: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
    ) -> list[EventResponse]:
        """Return upcoming events matching all supplied filters."""
        results = self._repo.search(
            name=name,
            venue=venue,
            category=category,
            date_from=date_from,
            date_to=date_to,
            min_price=min_price,
            max_price=max_price,
        )
        return [EventResponse.model_validate(e) for e in results]

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------

    def update_event(self, event_id: str, payload: EventUpdateRequest) -> EventResponse:
        """
        Apply a partial update to an existing event.

        Parameters
        ----------
        event_id:
            UUID of the event to update.
        payload:
            Fields to change. Only non-``None`` fields are applied.

        Returns
        -------
        EventResponse
            The event after the update.

        Raises
        ------
        HTTPException (404)
            If the event does not exist.
        HTTPException (409)
            If the new ``event_code`` is already owned by another event.
        """
        event = self._get_or_404(event_id)

        if payload.event_code is not None:
            if self._repo.code_exists_for_other(payload.event_code, exclude_id=event_id):
                raise _duplicate_code(payload.event_code)

        updates = payload.model_dump(exclude_none=True)
        updated = self._repo.update(event, updates)
        return EventResponse.model_validate(updated)

    # ------------------------------------------------------------------
    # Delete
    # ------------------------------------------------------------------

    def delete_event(self, event_id: str) -> None:
        """
        Hard-delete an event.

        Raises
        ------
        HTTPException (404)  if the event does not exist.
        """
        event = self._get_or_404(event_id)
        self._repo.delete(event)

    # ------------------------------------------------------------------
    # Add seats
    # ------------------------------------------------------------------

    def add_seats(self, event_id: str, count: int) -> EventResponse:
        """
        Add *count* seats to an event.

        Parameters
        ----------
        event_id:
            UUID of the event.
        count:
            Number of seats to add. Must be >= 1.

        Returns
        -------
        EventResponse
            The event with updated ``seats_available``.

        Raises
        ------
        HTTPException (404)
            If the event does not exist.
        HTTPException (422)
            If *count* < 1.
        """
        if count < 1:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="seats must be at least 1.",
            )
        event = self._get_or_404(event_id)
        updated = self._repo.add_seats(event, count)
        return EventResponse.model_validate(updated)
