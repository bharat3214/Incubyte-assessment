"""
api/routes/auth.py — Authentication endpoints.

Routes
------
POST /api/auth/register   Register a new user account.
POST /api/auth/login      Authenticate and receive a JWT.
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
)
def register(
    payload: UserRegisterRequest,
    db: Session = Depends(get_db),
) -> UserResponse:
    """
    Create a new user account.

    - **email**: must be unique across all users
    - **password**: minimum 6 characters
    - **name**: display name

    Returns the created user (without password). Role is always `user`.
    """
    return AuthService(db).register(payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Login and receive a JWT",
)
def login(
    payload: UserLoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """
    Authenticate with email + password.

    Returns a Bearer JWT that must be included in the `Authorization` header
    of all protected endpoints.
    """
    return AuthService(db).login(payload.email, payload.password)
