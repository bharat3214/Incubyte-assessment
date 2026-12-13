"""
tests/conftest.py — Shared pytest fixtures.

Strategy
--------
- One real PostgreSQL test database (TEST_POSTGRES_DB from settings).
- Tables are created once per test session via Base.metadata.create_all().
- Each test runs inside a transaction that is rolled back after the test,
  keeping tests isolated without recreating the schema every time.
- A TestClient is provided for API tests with the DB dependency overridden.

Fixture hierarchy
-----------------
db_session  →  client  →  user_token / admin_token  →  auth_headers / admin_headers
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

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

    Keeps the test database clean without truncating tables between tests.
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


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------

@pytest.fixture()
def registered_user(client: TestClient) -> dict[str, Any]:
    """Register a regular user and return the response body."""
    resp = client.post(
        "/api/auth/register",
        json={"email": "testuser@example.com", "password": "Password1!", "name": "Test User"},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


@pytest.fixture()
def registered_admin(client: TestClient, db_session: Session) -> dict[str, Any]:
    """
    Register a user and promote them to admin directly in the DB.
    Returns the user dict with role == 'admin'.
    """
    resp = client.post(
        "/api/auth/register",
        json={"email": "adminuser@example.com", "password": "Password1!", "name": "Admin User"},
    )
    assert resp.status_code == 201, resp.text
    user_data = resp.json()

    # Promote to admin via direct DB update (no admin-creation endpoint exists)
    from app.models.user import User
    user = db_session.get(User, user_data["id"])
    user.role = "admin"
    db_session.flush()

    user_data["role"] = "admin"
    return user_data


@pytest.fixture()
def user_token(client: TestClient, registered_user) -> str:
    """Return a valid JWT for the regular test user."""
    resp = client.post(
        "/api/auth/login",
        json={"email": "testuser@example.com", "password": "Password1!"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.fixture()
def admin_token(client: TestClient, registered_admin) -> str:
    """Return a valid JWT for the admin test user."""
    resp = client.post(
        "/api/auth/login",
        json={"email": "adminuser@example.com", "password": "Password1!"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.fixture()
def auth_headers(user_token: str) -> dict[str, str]:
    """Authorization headers for a regular user."""
    return {"Authorization": f"Bearer {user_token}"}


@pytest.fixture()
def admin_headers(admin_token: str) -> dict[str, str]:
    """Authorization headers for an admin user."""
    return {"Authorization": f"Bearer {admin_token}"}


# ---------------------------------------------------------------------------
# Event factory helper
# ---------------------------------------------------------------------------

def make_event_payload(
    *,
    event_code: str = "EVT-001",
    name: str = "Test Concert",
    venue: str = "Test Arena",
    category: str = "concert",
    date_time: str | None = None,
    ticket_price: float = 50.00,
    seats_available: int = 100,
) -> dict[str, Any]:
    """
    Return a valid event creation payload dict.

    *date_time* defaults to 30 days from now (UTC ISO-8601 string).
    Override any field to test edge cases.
    """
    if date_time is None:
        future = datetime.now(timezone.utc) + timedelta(days=30)
        date_time = future.isoformat()
    return {
        "event_code": event_code,
        "name": name,
        "venue": venue,
        "category": category,
        "date_time": date_time,
        "ticket_price": ticket_price,
        "seats_available": seats_available,
    }
