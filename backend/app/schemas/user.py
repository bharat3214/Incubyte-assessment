"""
schemas/user.py — Pydantic request/response models for users and auth.

All inbound string fields strip surrounding whitespace automatically via
``model_config``. Email is lowercased by Pydantic's ``EmailStr`` validator.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------------------------------------------------------------------------
# Shared config: strip whitespace on all string fields
# ---------------------------------------------------------------------------
_stripped = ConfigDict(str_strip_whitespace=True, from_attributes=True)


# ---------------------------------------------------------------------------
# Request bodies
# ---------------------------------------------------------------------------

class UserRegisterRequest(BaseModel):
    """Payload for ``POST /api/auth/register``."""

    model_config = _stripped

    email: EmailStr
    password: str = Field(..., min_length=6, description="Minimum 6 characters.")
    name: str = Field(..., min_length=1, max_length=255, description="Display name.")


class UserLoginRequest(BaseModel):
    """Payload for ``POST /api/auth/login``."""

    model_config = _stripped

    email: EmailStr
    password: str = Field(..., min_length=1)


# ---------------------------------------------------------------------------
# Response bodies
# ---------------------------------------------------------------------------

class UserResponse(BaseModel):
    """
    Public representation of a user.

    The ``hashed_password`` field is intentionally absent — it must never
    appear in any API response.
    """

    model_config = _stripped

    id: str
    email: EmailStr
    name: str
    role: str
    created_at: datetime


class TokenResponse(BaseModel):
    """JWT token returned after a successful login."""

    access_token: str
    token_type: str = "bearer"
