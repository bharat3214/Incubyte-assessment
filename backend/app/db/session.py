"""
db/session.py — SQLAlchemy engine and session factory.

Provides:
- `engine`       : the SQLAlchemy Engine (used by Alembic and tests)
- `SessionLocal` : a sessionmaker factory for request-scoped sessions
- `get_db`       : FastAPI dependency that yields a session and closes it
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# ---------------------------------------------------------------------------
# Engine — connection pool shared across the process
# ---------------------------------------------------------------------------
engine = create_engine(
    settings.database_url,
    # Keep a small pool; connections are cheap for Postgres
    pool_pre_ping=True,  # drops stale connections before use
    pool_size=10,
    max_overflow=20,
)

# ---------------------------------------------------------------------------
# Session factory
# ---------------------------------------------------------------------------
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,  # keep attributes accessible after commit
)


# ---------------------------------------------------------------------------
# FastAPI dependency
# ---------------------------------------------------------------------------
def get_db() -> Generator[Session, None, None]:
    """
    Yield a database session for the duration of a single request.

    Usage in a route:
        def my_route(db: Session = Depends(get_db)): ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
