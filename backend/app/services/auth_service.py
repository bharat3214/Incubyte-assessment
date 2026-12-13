"""
services/auth_service.py — Business logic for user registration and login.

Responsibilities
----------------
- Validate uniqueness of email before creating a user.
- Hash passwords before they reach the repository.
- Verify passwords and issue JWTs on login.
- Never return hashed_password in any outward-facing object.
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import TokenResponse, UserRegisterRequest, UserResponse


class AuthService:
    """Handles user registration and authentication."""

    def __init__(self, db: Session) -> None:
        self._repo = UserRepository(db)

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register(self, payload: UserRegisterRequest) -> UserResponse:
        """
        Register a new user.

        Raises
        ------
        HTTP 409  if the email is already taken.
        """
        if self._repo.email_exists(payload.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists.",
            )

        user: User = self._repo.create(
            email=payload.email,
            name=payload.name,
            hashed_password=hash_password(payload.password),
            role="user",
        )
        return UserResponse.model_validate(user)

    # ------------------------------------------------------------------
    # Login
    # ------------------------------------------------------------------

    def login(self, email: str, password: str) -> TokenResponse:
        """
        Authenticate a user and return a JWT.

        Raises
        ------
        HTTP 401  if credentials are wrong or the user does not exist.
        """
        _invalid = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

        user = self._repo.get_by_email(email)
        if user is None:
            raise _invalid
        if not verify_password(password, user.hashed_password):
            raise _invalid

        token = create_access_token(
            subject=user.id,
            extra_claims={"role": user.role, "email": user.email},
        )
        return TokenResponse(access_token=token, token_type="bearer")
