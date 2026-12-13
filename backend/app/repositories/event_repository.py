"""
repositories/event_repository.py — Data-access layer for the Event model.

All DB I/O for events lives here. The service layer calls this class and
never touches the DB directly.

Design notes
------------
- Uses SQLAlchemy 2-style ``select()`` throughout (consistent with other repos).
- ``flush()`` after inserts assigns the generated UUID within the current
  transaction without committing, which keeps test-rollback isolation intact.
- ``update()`` accepts an arbitrary ``dict[str, Any]`` and applies only the
  keys that correspond to real Event columns, preventing accidental field injection.
"""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

# Optional imports for search filters
from sqlalchemy import and_

from app.models.event import Event

# Column names that are safe to bulk-set via update()
_UPDATABLE_COLUMNS: frozenset[str] = frozenset(
    {
        "event_code",
        "name",
        "venue",
        "category",
        "date_time",
        "ticket_price",
        "seats_available",
    }
)


class EventRepository:
    """CRUD + query operations for the ``events`` table."""

    def __init__(self, db: Session) -> None:
        self._db = db

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------

    def get_by_id(self, event_id: str) -> Event | None:
        """Return the event with *event_id*, or ``None`` if not found."""
        return self._db.get(Event, event_id)

    def get_by_code(self, event_code: str) -> Event | None:
        """Return the event whose ``event_code`` equals *event_code*, or ``None``."""
        stmt = select(Event).where(Event.event_code == event_code)
        return self._db.execute(stmt).scalars().first()

    def code_exists(self, event_code: str) -> bool:
        """Return ``True`` if any event already uses *event_code*."""
        stmt = select(exists().where(Event.event_code == event_code))
        return bool(self._db.execute(stmt).scalar())

    def code_exists_for_other(self, event_code: str, exclude_id: str) -> bool:
        """
        Return ``True`` if another event (not *exclude_id*) uses *event_code*.

        This lets an event be updated to its own existing code without
        triggering a false duplicate error.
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
        Return all events whose ``date_time`` is strictly in the future.

        Results are ordered by ``date_time`` ascending (soonest first).
        The comparison uses timezone-aware UTC so it is correct regardless
        of where the application runs.
        """
        now = datetime.now(timezone.utc)
        stmt = (
            select(Event)
            .where(Event.date_time > now)
            .order_by(Event.date_time.asc())
        )
        return list(self._db.execute(stmt).scalars().all())

    def search(
        self,
        *,
        name: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
    ) -> list[Event]:
        """
        Return upcoming events matching all supplied filters (AND semantics).

        All parameters are optional. Omitted parameters are not filtered on.
        Only future events (date_time > now) are ever returned.
        Results are ordered date_time ascending.
        """
        now = datetime.now(timezone.utc)
        conditions = [Event.date_time > now]

        if name:
            conditions.append(Event.name.ilike(f"%{name}%"))
        if venue:
            conditions.append(Event.venue.ilike(f"%{venue}%"))
        if category:
            conditions.append(Event.category == category)
        if date_from:
            conditions.append(Event.date_time >= date_from)
        if date_to:
            conditions.append(Event.date_time <= date_to)
        if min_price is not None:
            conditions.append(Event.ticket_price >= min_price)
        if max_price is not None:
            conditions.append(Event.ticket_price <= max_price)

        stmt = (
            select(Event)
            .where(and_(*conditions))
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
        """
        Persist a new event and return the flushed instance.

        Leading/trailing whitespace is stripped from string fields.
        """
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

    def update(self, event: Event, updates: dict[str, Any]) -> Event:
        """
        Apply a partial update dict to *event* and flush.

        Only keys present in ``_UPDATABLE_COLUMNS`` are applied, so callers
        can safely pass ``payload.model_dump(exclude_none=True)`` without
        risking accidental writes to ``id`` or ``created_at``.
        """
        for field, value in updates.items():
            if field in _UPDATABLE_COLUMNS:
                setattr(event, field, value)
        self._db.flush()
        self._db.refresh(event)
        return event

    def add_seats(self, event: Event, count: int) -> Event:
        """
        Increment ``seats_available`` by *count* and flush.

        The caller is responsible for validating that *count* > 0.
        """
        event.seats_available += count
        self._db.flush()
        self._db.refresh(event)
        return event

    def delete(self, event: Event) -> None:
        """Hard-delete *event* from the database and flush."""
        self._db.delete(event)
        self._db.flush()
