"""
models/booking.py — Booking ORM model.

Columns
-------
id          : UUID primary key
user_id     : FK → users.id
event_id    : FK → events.id
tickets     : number of tickets booked (≥ 1)
total_price : ticket_price at booking time × tickets (Numeric for exactness)
booked_at   : UTC timestamp of the booking action
status      : 'confirmed' or 'cancelled'
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class BookingStatus(str):
    """String constants for the status enum."""
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class Booking(Base):
    """A ticket booking linking a user to an event."""

    __tablename__ = "bookings"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    event_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tickets: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    total_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )
    booked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    status: Mapped[str] = mapped_column(
        Enum("confirmed", "cancelled", name="booking_status"),
        nullable=False,
        default="confirmed",
        server_default="confirmed",
    )

    # Relationships
    user: Mapped["User"] = relationship(  # noqa: F821
        "User",
        back_populates="bookings",
    )
    event: Mapped["Event"] = relationship(  # noqa: F821
        "Event",
        back_populates="bookings",
    )

    def __repr__(self) -> str:
        return (
            f"<Booking id={self.id!r} user={self.user_id!r} "
            f"event={self.event_id!r} tickets={self.tickets} status={self.status!r}>"
        )
