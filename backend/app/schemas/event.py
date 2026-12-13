"""
schemas/event.py — Pydantic request/response models for events.
"""

from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

# Allowed category values (mirrors the DB enum)
EventCategory = Literal["concert", "conference", "sports", "theatre"]

_stripped = ConfigDict(str_strip_whitespace=True, from_attributes=True)


# ---------------------------------------------------------------------------
# Request bodies
# ---------------------------------------------------------------------------

class EventCreateRequest(BaseModel):
    """Payload for POST /api/events."""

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
    Payload for PUT /api/events/{id}.

    All fields are optional — only the supplied fields are updated
    (partial update / PATCH semantics via PUT).
    """

    model_config = _stripped

    event_code: Optional[str] = Field(None, min_length=1, max_length=50)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    venue: Optional[str] = Field(None, min_length=1, max_length=255)
    category: Optional[EventCategory] = None
    date_time: Optional[datetime] = None
    ticket_price: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    seats_available: Optional[int] = Field(None, ge=0)


# ---------------------------------------------------------------------------
# Response body
# ---------------------------------------------------------------------------

class EventResponse(BaseModel):
    """Public representation of an event."""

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
