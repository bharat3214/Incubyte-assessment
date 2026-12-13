"""
api/routes/bookings.py — Booking endpoints.

Routes
------
GET  /api/bookings/me          List logged-in user's bookings.
POST /api/bookings/{id}/cancel Cancel a booking (owner only).
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.booking import BookingResponse
from app.services.booking_service import BookingService

router = APIRouter()


@router.get(
    "/me",
    response_model=list[BookingResponse],
    status_code=status.HTTP_200_OK,
    summary="List my bookings",
)
def my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[BookingResponse]:
    """Return all bookings (confirmed and cancelled) for the authenticated user."""
    return BookingService(db).list_my_bookings(current_user)


@router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse,
    status_code=status.HTTP_200_OK,
    summary="Cancel a booking",
)
def cancel_booking(
    booking_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BookingResponse:
    """
    Cancel a booking.

    - Only the user who made the booking may cancel it.
    - Cancellation is not allowed after the event has started.
    - A booking cannot be cancelled twice.
    """
    return BookingService(db).cancel_booking(booking_id, current_user)
