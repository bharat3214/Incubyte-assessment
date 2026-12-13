"""
schemas/booking.py — Pydantic request/response models for bookings.
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

_stripped = ConfigDict(str_strip_whitespace=True, from_attributes=True)


class BookTicketsRequest(BaseModel):
    """Payload for POST /api/events/{id}/book."""
    model_config = _stripped
    tickets: int = Field(..., ge=1, description="Number of tickets to book (minimum 1).")


class BookingResponse(BaseModel):
    """Public representation of a booking."""
    model_config = _stripped

    id: str
    event_id: str
    user_id: str
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: str


__all__ = ["BookTicketsRequest", "BookingResponse"]
