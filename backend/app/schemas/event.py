"""
schemas/event.py — Pydantic request/response models for events.

``EventCategory`` is exported so other modules (e.g. search schemas)
can import it without duplicating the literal.
"""

from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

# ---------------------------------------------------------------------------
# Shared types
# ---------------------------------------------------------------------------

# Mirrors the ``event_category`` DB enum.
EventCategory = Literal["concert", "conference", "sports", "theatre"]

_stripped = ConfigDict(str_strip_whitespace=True, from_attributes=True)


# ---------------------------------------------------------------------------
# Request bodies
# ---------------------------------------------------------------------------

class EventCreateRequest(BaseModel):
    """
    Payload for ``POST /api/events``.

    Validation rules
    ----------------
    - ``event_code``: 1–50 characters.
    - ``ticket_price``: non-negative, up to 2 decimal places.
    - ``seats_available``: non-negative integer.
    - ``category``: one of ``concert | conference | sports | theatre``.
    """

    model_config = _stripped

    event_code: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=255)
    venue: str = Field(..., min_length=1, max_length=255)
    category: EventCategory
    date_time: datetime
    ticket_price: Decimal = Field(..., ge=0, decimal_places=2)
    seats_available: int = Field(..., ge=0)


class EventUpdateRequest(BaseModel):
    """
    Payload for ``PUT /api/events/{id}``.

    All fields are optional.  Only the supplied non-``None`` fields are
    written to the database (partial-update semantics via PUT).
    """

    model_config = _stripped

    event_code: Optional[str] = Field(None, min_length=1, max_length=50)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    venue: Optional[str] = Field(None, min_length=1, max_length=255)
    category: Optional[EventCategory] = None
    date_time: Optional[datetime] = None
    ticket_price: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    seats_available: Optional[int] = Field(None, ge=0)


class AddSeatsRequest(BaseModel):
    """Payload for ``POST /api/events/{id}/add-seats``."""

    model_config = _stripped

    seats: int = Field(..., ge=1, description="Number of seats to add (minimum 1).")


# ---------------------------------------------------------------------------
# Response body
# ---------------------------------------------------------------------------

class EventResponse(BaseModel):
    """
    Public representation of an event.

    Returned by all event endpoints.  ``created_at`` is included for
    audit purposes and is always UTC.
    """

    model_config = _stripped

    id: str
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: Decimal
    seats_available: int
    created_at: datetime


# ---------------------------------------------------------------------------
# Exports
# ---------------------------------------------------------------------------

__all__ = [
    "EventCategory",
    "EventCreateRequest",
    "EventUpdateRequest",
    "AddSeatsRequest",
    "EventResponse",
]
