"""
services/event_service.py — Business logic for events.

Responsibilities
----------------
- Enforce unique event_code on create and update.
- Delegate all DB operations to EventRepository.
- Return typed Pydantic response objects — never raw ORM instances.
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.event_repository import EventRepository
from app.schemas.event import (
    EventCreateRequest,
    EventResponse,
    EventUpdateRequest,
)


class EventService:
    """Handles event CRUD and listing."""

    def __init__(self, db: Session) -> None:
        self._repo = EventRepository(db)

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------

    def create_event(self, payload: EventCreateRequest) -> EventResponse:
        """
        Create a new event.

        Raises
        ------
        HTTP 409  if the event_code is already taken.
        """
        if self._repo.code_exists(payload.event_code):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Event code '{payload.event_code}' is already in use.",
            )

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
    # Read (list)
    # ------------------------------------------------------------------

    def list_upcoming(self) -> list[EventResponse]:
        """Return all upcoming events ordered by date ascending."""
        return [EventResponse.model_validate(e) for e in self._repo.list_upcoming()]

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------

    def update_event(self, event_id: str, payload: EventUpdateRequest) -> EventResponse:
        """
        Update an existing event.

        Raises
        ------
        HTTP 404  if the event does not exist.
        HTTP 409  if the new event_code is already used by another event.
        """
        event = self._repo.get_by_id(event_id)
        if event is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found.",
            )

        # Unique-code check: reject only if another event owns this code
        if payload.event_code is not None:
            if self._repo.code_exists_for_other(payload.event_code, exclude_id=event_id):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Event code '{payload.event_code}' is already in use.",
                )

        updates = payload.model_dump(exclude_none=True)
        updated = self._repo.update(event, updates)
        return EventResponse.model_validate(updated)

    # ------------------------------------------------------------------
    # Delete
    # ------------------------------------------------------------------

    def delete_event(self, event_id: str) -> None:
        """
        Delete an event.

        Raises
        ------
        HTTP 404  if the event does not exist.
        """
        event = self._repo.get_by_id(event_id)
        if event is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found.",
            )
        self._repo.delete(event)
