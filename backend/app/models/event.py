"""
models/event.py — Event ORM model.

Columns
-------
id               : UUID primary key
event_code       : short unique identifier (e.g. "CONF-2026-01")
name             : human-readable event name
venue            : location string
category         : one of concert | conference | sports | theatre
date_time        : UTC datetime when the event starts
ticket_price     : price per ticket (stored as Numeric for exact arithmetic)
seats_available  : remaining bookable seats (decremented on booking)
created_at       : UTC timestamp set on insert
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import DateTime, Enum, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class EventCategory(str):
    """String constants for the category enum."""
    CONCERT = "concert"
    CONFERENCE = "conference"
    SPORTS = "sports"
    THEATRE = "theatre"


class Event(Base):
    """A bookable event."""

    __tablename__ = "events"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    event_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    venue: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    category: Mapped[str] = mapped_column(
        Enum("concert", "conference", "sports", "theatre", name="event_category"),
        nullable=False,
    )
    date_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )
    ticket_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )
    seats_available: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    # Relationship — back-populates Booking.event
    bookings: Mapped[list["Booking"]] = relationship(  # noqa: F821
        "Booking",
        back_populates="event",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return (
            f"<Event id={self.id!r} code={self.event_code!r} "
            f"name={self.name!r} seats={self.seats_available}>"
        )
