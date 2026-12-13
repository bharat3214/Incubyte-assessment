"""
repositories/booking_repository.py — Data-access layer for the Booking model.

Concurrency note
----------------
``create_booking`` uses ``SELECT ... FOR UPDATE`` on the Event row to prevent
overbooking under concurrent requests. The lock is held for the duration of
the enclosing transaction, so two simultaneous booking requests for the last
seat will serialise correctly.
"""

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.event import Event


class BookingRepository:
    """CRUD operations for the ``bookings`` table."""

    def __init__(self, db: Session) -> None:
        self._db = db

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------

    def get_by_id(self, booking_id: str) -> Booking | None:
        """Return the booking with *booking_id*, or ``None``."""
        return self._db.get(Booking, booking_id)

    def list_by_user(self, user_id: str) -> list[Booking]:
        """Return all bookings (any status) belonging to *user_id*."""
        stmt = (
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc())
        )
        return list(self._db.execute(stmt).scalars().all())

    # ------------------------------------------------------------------
    # Writes
    # ------------------------------------------------------------------

    def create_booking(
        self,
        user_id: str,
        event_id: str,
        tickets: int,
        ticket_price: Decimal,
    ) -> Booking:
        """
        Atomically reserve *tickets* seats and create a Booking record.

        Uses ``SELECT ... FOR UPDATE`` on the Event row so concurrent requests
        serialise and overbooking cannot occur.

        The caller must already have validated:
        - tickets >= 1
        - event is in the future
        - seats_available >= tickets (checked again inside the lock)

        Raises
        ------
        ValueError
            If the event has fewer seats than requested (detected under lock).
        """
        # Lock the event row for the duration of this transaction
        stmt = (
            select(Event)
            .where(Event.id == event_id)
            .with_for_update()
        )
        event = self._db.execute(stmt).scalars().first()
        if event is None:
            raise ValueError("event_not_found")

        if event.seats_available < tickets:
            raise ValueError("not_enough_seats")

        # Decrement seats
        event.seats_available -= tickets

        # Create booking record
        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            total_price=ticket_price * tickets,
            booked_at=datetime.now(timezone.utc),
            status="confirmed",
        )
        self._db.add(booking)
        self._db.flush()
        self._db.refresh(booking)
        return booking

    def cancel_booking(self, booking: Booking) -> Booking:
        """
        Mark *booking* as cancelled and return its seats to the event.

        Uses ``SELECT ... FOR UPDATE`` on the Event row for atomicity.
        The caller must have verified the booking is owned by the requesting
        user, is currently confirmed, and the event has not yet started.
        """
        # Lock event row
        stmt = (
            select(Event)
            .where(Event.id == booking.event_id)
            .with_for_update()
        )
        event = self._db.execute(stmt).scalars().first()
        if event:
            event.seats_available += booking.tickets

        booking.status = "cancelled"
        self._db.flush()
        self._db.refresh(booking)
        return booking
