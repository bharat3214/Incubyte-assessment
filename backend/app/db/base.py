"""
db/base.py — Declarative base for all SQLAlchemy ORM models.

Import this Base in every model module so Alembic can discover
all tables via Base.metadata.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Shared declarative base. All ORM models inherit from this."""
    pass
