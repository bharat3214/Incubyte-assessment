"""
api/routes/auth.py — Authentication endpoints.

All routes are public (no JWT required).

Routes
------
POST /api/auth/register   Create a new user account.
POST /api/auth/login      Authenticate and receive a JWT access token.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import TokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse
from app.services.auth_service import AuthService

router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    responses={
        201: {"description": "User created successfully."},
        409: {"description": "Email is already registered."},
        422: {"description": "Validation error (missing/invalid fields)."},
    },
)
def register(
    payload: UserRegisterRequest,
    db: Session = Depends(get_db),
) -> UserResponse:
    """
    Create a new user account.

    - **email** must be unique across all users.
    - **password** must be at least 6 characters.
    - **name** is a display name (1–255 characters).

    The returned user object never includes the password or its hash.
    The new account is always assigned ``role = "user"``.
    """
    return AuthService(db).register(payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Login and receive a JWT",
    responses={
        200: {"description": "Authentication successful; token returned."},
        401: {"description": "Invalid email or password."},
        422: {"description": "Validation error (missing/invalid fields)."},
    },
)
def login(
    payload: UserLoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """
    Authenticate with email + password.

    Returns a **Bearer JWT** that must be sent in the ``Authorization``
    header of all protected endpoints:

    ```
    Authorization: Bearer <access_token>
    ```
    """
    return AuthService(db).login(payload.email, payload.password)
