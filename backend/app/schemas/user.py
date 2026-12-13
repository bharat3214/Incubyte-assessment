"""
schemas/user.py — Pydantic request/response models for users and auth.
"""

from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


# ---------------------------------------------------------------------------
# Request bodies
# ---------------------------------------------------------------------------

class UserRegisterRequest(BaseModel):
    """Payload for POST /api/auth/register."""

    email: EmailStr
    password: str = Field(..., min_length=6)
    name: str = Field(..., min_length=1, max_length=255)


class UserLoginRequest(BaseModel):
    """Payload for POST /api/auth/login."""

    email: EmailStr
    password: str


# ---------------------------------------------------------------------------
# Response bodies
# ---------------------------------------------------------------------------

class UserResponse(BaseModel):
    """Public representation of a user — never exposes the password."""

    id: str
    email: EmailStr
    name: str
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """JWT token returned after a successful login."""

    access_token: str
    token_type: str = "bearer"
