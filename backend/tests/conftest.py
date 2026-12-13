"""
tests/conftest.py — Shared pytest fixtures.

Strategy
--------
- One real PostgreSQL test database (TEST_POSTGRES_DB from settings).
- Tables are created once per test session via Base.metadata.create_all().
- Each test runs inside a transaction that is rolled back after the test,
  keeping tests isolated without recreating the schema every time.
- An httpx AsyncClient (via TestClient wrapper) is provided for API tests.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session

# Import all models so Base.metadata is fully populated before create_all
import app.models  # noqa: F401
from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.main import app


# ---------------------------------------------------------------------------
# Engine pointed at the TEST database
# ---------------------------------------------------------------------------
test_engine = create_engine(
    settings.test_database_url,
    pool_pre_ping=True,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


# ---------------------------------------------------------------------------
# Session-scoped: create all tables once, drop them at the end
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session", autouse=True)
def create_tables():
    """Create the full schema in the test DB before any test runs."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


# ---------------------------------------------------------------------------
# Function-scoped: each test gets its own rolled-back transaction
# ---------------------------------------------------------------------------
@pytest.fixture()
def db_session() -> Session:
    """
    Yield a DB session that is rolled back after each test.

    This keeps the test database clean without truncating tables between tests.
    """
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


# ---------------------------------------------------------------------------
# Override FastAPI's get_db dependency to use the test session
# ---------------------------------------------------------------------------
@pytest.fixture()
def client(db_session: Session) -> TestClient:
    """
    HTTP test client with the DB dependency overridden to use the
    per-test rolled-back session.
    """

    def override_get_db():
        try:
            yield db_session
        finally:
            pass  # rollback handled by db_session fixture

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
