"""
services/auth_service.py — Business logic for user registration and login.

Responsibilities
----------------
- Validate uniqueness of email before creating a user.
- Hash passwords before they reach the repository.
- Verify passwords and issue JWTs on login.
- Never return ``hashed_password`` in any outward-facing object.

The service layer holds all business rules. Routers delegate to this
class and only handle HTTP concerns (request parsing, response shaping).
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.repositories.user_repository import UserRepository
from app.schemas.user import TokenResponse, UserRegisterRequest, UserResponse

# Reuse a single exception instance for every "wrong credentials" response.
# This prevents timing-based user enumeration: both "user not found" and
# "wrong password" return exactly the same response.
_INVALID_CREDENTIALS = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Incorrect email or password.",
    headers={"WWW-Authenticate": "Bearer"},
)


class AuthService:
    """Handles user registration and authentication."""

    def __init__(self, db: Session) -> None:
        self._repo = UserRepository(db)

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register(self, payload: UserRegisterRequest) -> UserResponse:
        """
        Register a new user account.

        Strips and lowercases the email before the uniqueness check so
        ``Alice@Example.com`` and ``alice@example.com`` are treated as
        the same address.

        Parameters
        ----------
        payload:
            Validated registration data (email, password, name).

        Returns
        -------
        UserResponse
            Public representation of the created user (no password).

        Raises
        ------
        HTTPException (409)
            If the email address is already registered.
        """
        if self._repo.email_exists(payload.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists.",
            )

        user = self._repo.create(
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
        Authenticate a user and return a signed JWT.

        Both "user not found" and "wrong password" raise the same 401 to
        prevent user enumeration attacks.

        Parameters
        ----------
        email:    The email address submitted by the client.
        password: The plain-text password submitted by the client.

        Returns
        -------
        TokenResponse
            Contains ``access_token`` (JWT) and ``token_type`` = ``'bearer'``.

        Raises
        ------
        HTTPException (401)
            If the user does not exist or the password is incorrect.
        """
        user = self._repo.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise _INVALID_CREDENTIALS

        token = create_access_token(
            subject=user.id,
            extra_claims={"role": user.role, "email": user.email},
        )
        return TokenResponse(access_token=token, token_type="bearer")
