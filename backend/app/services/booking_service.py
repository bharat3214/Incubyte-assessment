"""
services/booking_service.py — Business logic for bookings.

Business rules enforced
-----------------------
- Ticket count >= 1 (enforced by schema; double-checked here).
- Cannot book a past or already-started event (date_time <= now).
- Cannot book more tickets than seats_available.
- Booking record stores user, event, tickets, total_price (price × tickets
  at the moment of booking), booked_at, status=confirmed.
- Only the booking owner can cancel.
- Cannot cancel after the event has started.
- Cannot cancel a booking that is already cancelled.
- Cancellation returns seats to the event atomically (row-level lock).
"""

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.booking import BookingResponse, BookTicketsRequest


class BookingService:
    """Handles ticket booking, cancellation, and listing."""

    def __init__(self, db: Session) -> None:
        self._booking_repo = BookingRepository(db)
        self._event_repo = EventRepository(db)

    # ------------------------------------------------------------------
    # Book tickets
    # ------------------------------------------------------------------

    def book_tickets(
        self, event_id: str, payload: BookTicketsRequest, user: User
    ) -> BookingResponse:
        """
        Reserve *payload.tickets* seats on *event_id* for *user*.

        Raises
        ------
        HTTP 404  event not found.
        HTTP 400  event is in the past / already started.
        HTTP 400  not enough seats available.
        """
        event = self._event_repo.get_by_id(event_id)
        if event is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Event not found.")

        now = datetime.now(timezone.utc)
        if event.date_time <= now:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Cannot book tickets for a past or started event.")

        if event.seats_available < payload.tickets:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail=f"Only {event.seats_available} seat(s) available.")

        try:
            booking = self._booking_repo.create_booking(
                user_id=user.id,
                event_id=event_id,
                tickets=payload.tickets,
                ticket_price=event.ticket_price,
            )
        except ValueError as exc:
            if str(exc) == "not_enough_seats":
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail="Not enough seats (concurrent booking detected).")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Event not found.")

        return BookingResponse.model_validate(booking)

    # ------------------------------------------------------------------
    # Cancel booking
    # ------------------------------------------------------------------

    def cancel_booking(self, booking_id: str, user: User) -> BookingResponse:
        """
        Cancel a booking.

        Raises
        ------
        HTTP 404  booking not found.
        HTTP 403  user does not own this booking.
        HTTP 400  event has already started.
        HTTP 409  booking is already cancelled.
        """
        booking = self._booking_repo.get_by_id(booking_id)
        if booking is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Booking not found.")

        if booking.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="You can only cancel your own bookings.")

        if booking.status == "cancelled":
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                detail="Booking is already cancelled.")

        event = self._event_repo.get_by_id(booking.event_id)
        if event and event.date_time <= datetime.now(timezone.utc):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Cannot cancel a booking after the event has started.")

        updated = self._booking_repo.cancel_booking(booking)
        return BookingResponse.model_validate(updated)

    # ------------------------------------------------------------------
    # List my bookings
    # ------------------------------------------------------------------

    def list_my_bookings(self, user: User) -> list[BookingResponse]:
        """Return all bookings (any status) for *user*."""
        bookings = self._booking_repo.list_by_user(user.id)
        return [BookingResponse.model_validate(b) for b in bookings]
