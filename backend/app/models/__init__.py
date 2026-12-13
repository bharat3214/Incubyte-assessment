"""
models/__init__.py — Imports all ORM models so that Base.metadata is fully
populated when Alembic or the application imports this package.
"""

from app.models.user import User  # noqa: F401
from app.models.event import Event  # noqa: F401
from app.models.booking import Booking  # noqa: F401

__all__ = ["User", "Event", "Booking"]
