"""
core/security.py — Password hashing and JWT encode/decode helpers.

Intentionally keeps framework concerns out: no FastAPI imports here.
Services and dependencies call these pure functions.

Dependencies
------------
- ``passlib[bcrypt]``       password hashing
- ``python-jose[cryptography]``  JWT signing and verification
"""

from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt
from passlib.context import CryptContext

from app.core.config import settings

# ---------------------------------------------------------------------------
# Password hashing
# ---------------------------------------------------------------------------

# Single shared context — CryptContext is thread-safe and expensive to create.
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """Return the bcrypt hash of *plain_password*."""
    return _pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Return ``True`` if *plain_password* matches *hashed_password*.

    Uses a constant-time comparison internally (passlib handles this).
    """
    return _pwd_context.verify(plain_password, hashed_password)


# ---------------------------------------------------------------------------
# JWT
# ---------------------------------------------------------------------------

def create_access_token(
    subject: str,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """
    Create a signed JWT access token.

    Parameters
    ----------
    subject:
        Value stored in the ``sub`` claim (typically the user's UUID).
    extra_claims:
        Optional dict of additional claims merged into the payload
        (e.g. ``{"role": "admin", "email": "..."}``) .
        Standard claims (``sub``, ``exp``, ``iat``) take precedence and
        cannot be overridden via *extra_claims*.

    Returns
    -------
    str
        URL-safe, dot-separated JWT string.
    """
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)

    payload: dict[str, Any] = {
        "sub": str(subject),
        "iat": now,
        "exp": expire,
    }
    if extra_claims:
        # Merge but protect the standard claims from being overwritten.
        for key, value in extra_claims.items():
            if key not in ("sub", "iat", "exp"):
                payload[key] = value

    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    """
    Decode and verify a JWT access token.

    Parameters
    ----------
    token:
        Raw JWT string from an ``Authorization: Bearer <token>`` header.

    Returns
    -------
    dict[str, Any]
        The decoded payload.

    Raises
    ------
    jose.JWTError
        If the token is malformed, has an invalid signature, or is expired.
        Callers (e.g. ``deps.get_current_user``) should catch this and
        raise an appropriate HTTP 401.
    """
    return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
