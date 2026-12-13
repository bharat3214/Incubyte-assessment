"""
tests/test_auth.py — TDD RED phase: failing tests for auth endpoints.

Endpoints under test
--------------------
POST /api/auth/register   — register a new user
POST /api/auth/login      — login and receive a JWT

All tests in this file should FAIL until Commit 5 (GREEN) implements
the auth router, service, and repository.
"""

import pytest
from fastapi.testclient import TestClient


# ---------------------------------------------------------------------------
# POST /api/auth/register
# ---------------------------------------------------------------------------

class TestRegister:
    """Tests for user registration."""

    def test_register_success_returns_201(self, client: TestClient):
        """A valid registration payload returns HTTP 201."""
        response = client.post(
            "/api/auth/register",
            json={
                "email": "alice@example.com",
                "password": "StrongPass1!",
                "name": "Alice",
            },
        )
        assert response.status_code == 201

    def test_register_response_body_contains_id_email_role(self, client: TestClient):
        """Response body includes id, email, and role (never the password)."""
        response = client.post(
            "/api/auth/register",
            json={
                "email": "bob@example.com",
                "password": "StrongPass1!",
                "name": "Bob",
            },
        )
        body = response.json()
        assert "id" in body
        assert body["email"] == "bob@example.com"
        assert body["role"] == "user"
        assert "password" not in body
        assert "hashed_password" not in body

    def test_register_duplicate_email_returns_409(self, client: TestClient):
        """Registering the same email twice returns HTTP 409 Conflict."""
        payload = {"email": "carol@example.com", "password": "StrongPass1!", "name": "Carol"}
        client.post("/api/auth/register", json=payload)
        response = client.post("/api/auth/register", json=payload)
        assert response.status_code == 409

    def test_register_missing_email_returns_422(self, client: TestClient):
        """Missing required field 'email' returns HTTP 422 Unprocessable Entity."""
        response = client.post(
            "/api/auth/register",
            json={"password": "StrongPass1!", "name": "Dave"},
        )
        assert response.status_code == 422

    def test_register_missing_password_returns_422(self, client: TestClient):
        """Missing required field 'password' returns HTTP 422."""
        response = client.post(
            "/api/auth/register",
            json={"email": "dave@example.com", "name": "Dave"},
        )
        assert response.status_code == 422

    def test_register_invalid_email_format_returns_422(self, client: TestClient):
        """A malformed email address returns HTTP 422."""
        response = client.post(
            "/api/auth/register",
            json={"email": "not-an-email", "password": "StrongPass1!", "name": "Eve"},
        )
        assert response.status_code == 422

    def test_register_default_role_is_user(self, client: TestClient):
        """Newly registered users get role='user' by default."""
        response = client.post(
            "/api/auth/register",
            json={"email": "frank@example.com", "password": "StrongPass1!", "name": "Frank"},
        )
        assert response.json()["role"] == "user"


# ---------------------------------------------------------------------------
# POST /api/auth/login
# ---------------------------------------------------------------------------

class TestLogin:
    """Tests for user login."""

    @pytest.fixture(autouse=True)
    def _register_user(self, client: TestClient):
        """Register a test user before each login test."""
        client.post(
            "/api/auth/register",
            json={
                "email": "loginuser@example.com",
                "password": "StrongPass1!",
                "name": "Login User",
            },
        )

    def test_login_success_returns_200(self, client: TestClient):
        """Valid credentials return HTTP 200."""
        response = client.post(
            "/api/auth/login",
            json={"email": "loginuser@example.com", "password": "StrongPass1!"},
        )
        assert response.status_code == 200

    def test_login_response_contains_access_token(self, client: TestClient):
        """Successful login returns a JWT access_token and token_type='bearer'."""
        response = client.post(
            "/api/auth/login",
            json={"email": "loginuser@example.com", "password": "StrongPass1!"},
        )
        body = response.json()
        assert "access_token" in body
        assert body["token_type"] == "bearer"
        # Token must be a non-empty string
        assert isinstance(body["access_token"], str)
        assert len(body["access_token"]) > 0

    def test_login_wrong_password_returns_401(self, client: TestClient):
        """Wrong password returns HTTP 401 Unauthorized."""
        response = client.post(
            "/api/auth/login",
            json={"email": "loginuser@example.com", "password": "WrongPassword!"},
        )
        assert response.status_code == 401

    def test_login_nonexistent_email_returns_401(self, client: TestClient):
        """Login with an email that was never registered returns HTTP 401."""
        response = client.post(
            "/api/auth/login",
            json={"email": "ghost@example.com", "password": "StrongPass1!"},
        )
        assert response.status_code == 401

    def test_login_missing_email_returns_422(self, client: TestClient):
        """Missing email field returns HTTP 422."""
        response = client.post(
            "/api/auth/login",
            json={"password": "StrongPass1!"},
        )
        assert response.status_code == 422

    def test_login_missing_password_returns_422(self, client: TestClient):
        """Missing password field returns HTTP 422."""
        response = client.post(
            "/api/auth/login",
            json={"email": "loginuser@example.com"},
        )
        assert response.status_code == 422

    def test_login_token_is_valid_jwt(self, client: TestClient):
        """The returned access_token is a valid three-part JWT (header.payload.sig)."""
        response = client.post(
            "/api/auth/login",
            json={"email": "loginuser@example.com", "password": "StrongPass1!"},
        )
        token = response.json()["access_token"]
        parts = token.split(".")
        assert len(parts) == 3, "JWT must have exactly 3 dot-separated parts"
