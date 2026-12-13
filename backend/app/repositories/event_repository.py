"""
repositories/event_repository.py — Data-access layer for the Event model.

All DB I/O for events lives here. Services call this layer.

Design notes
------------
- Uses SQLAlchemy 2-style ``select()`` throughout.
- ``flush()`` after inserts assigns the server-generated id within the
  current transaction without committing, keeping test rollback isolation.
"""

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.models.event import Event


class EventRepository:
    """CRUD + query operations for the ``events`` table."""

    def __init__(self, db: Session) -> None:
        self._db = db

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------

    def get_by_id(self, event_id: str) -> Event | None:
        """Return the event with *event_id*, or ``None``."""
        return self._db.get(Event, event_id)

    def get_by_code(self, event_code: str) -> Event | None:
        """Return the event with *event_code*, or ``None``."""
        stmt = select(Event).where(Event.event_code == event_code)
        return self._db.execute(stmt).scalars().first()

    def code_exists(self, event_code: str) -> bool:
        """Return ``True`` if any event has this event_code."""
        stmt = select(exists().where(Event.event_code == event_code))
        return bool(self._db.execute(stmt).scalar())

    def code_exists_for_other(self, event_code: str, exclude_id: str) -> bool:
        """
        Return ``True`` if another event (not *exclude_id*) uses *event_code*.

        Used during updates to allow an event to keep its own code.
        """
        stmt = select(
            exists().where(
                Event.event_code == event_code,
                Event.id != exclude_id,
            )
        )
        return bool(self._db.execute(stmt).scalar())

    def list_upcoming(self) -> list[Event]:
        """
        Return all events whose date_time is in the future, ordered soonest first.
        """
        now = datetime.now(timezone.utc)
        stmt = (
            select(Event)
            .where(Event.date_time > now)
            .order_by(Event.date_time.asc())
        )
        return list(self._db.execute(stmt).scalars().all())

    # ------------------------------------------------------------------
    # Writes
    # ------------------------------------------------------------------

    def create(
        self,
        event_code: str,
        name: str,
        venue: str,
        category: str,
        date_time: datetime,
        ticket_price: Decimal,
        seats_available: int,
    ) -> Event:
        """Persist a new event and return the saved instance."""
        event = Event(
            event_code=event_code.strip(),
            name=name.strip(),
            venue=venue.strip(),
            category=category,
            date_time=date_time,
            ticket_price=ticket_price,
            seats_available=seats_available,
        )
        self._db.add(event)
        self._db.flush()
        self._db.refresh(event)
        return event

    def update(self, event: Event, updates: dict) -> Event:
        """
        Apply a dict of field→value updates to *event* and flush.

        Only keys present in *updates* are changed; ``None`` values are skipped
        so callers can pass the full (optional-field) payload safely.
        """
        for field, value in updates.items():
            if value is not None:
                setattr(event, field, value)
        self._db.flush()
        self._db.refresh(event)
        return event

    def delete(self, event: Event) -> None:
        """Hard-delete *event* from the database."""
        self._db.delete(event)
        self._db.flush()
