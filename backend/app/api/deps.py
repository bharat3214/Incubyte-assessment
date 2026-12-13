"""
api/deps.py — Reusable FastAPI dependency functions.

Provides
--------
get_current_user
    Extracts and validates the Bearer JWT from the ``Authorization`` header,
    then returns the authenticated ``User`` ORM object.

require_admin
    Builds on ``get_current_user`` and additionally enforces ``role == 'admin'``.

Usage in routes
---------------
    from app.api.deps import get_current_user, require_admin

    # Any logged-in user:
    @router.get("/me")
    def me(user: User = Depends(get_current_user)): ...

    # Admins only:
    @router.post("/events")
    def create_event(admin: User = Depends(require_admin)): ...
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User

# auto_error=True (default): FastAPI returns 403 when the Authorization
# header is absent rather than passing None to the dependency.
_bearer = HTTPBearer(auto_error=True)

# Reusable exception — same message for every auth failure to avoid leaking
# whether a token exists vs. is invalid vs. is expired.
_CREDENTIALS_EXCEPTION = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials.",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    """
    Validate the Bearer JWT and return the authenticated ``User``.

    Steps
    -----
    1. Decode and verify the token signature + expiry.
    2. Extract the ``sub`` claim (user UUID).
    3. Load the user from the DB — raises 401 if the account was deleted
       since the token was issued.

    Raises
    ------
    HTTP 401
        Token is missing, malformed, expired, or the user no longer exists.
    """
    try:
        payload = decode_access_token(credentials.credentials)
        user_id: str | None = payload.get("sub")
        if not user_id:
            raise _CREDENTIALS_EXCEPTION
    except JWTError:
        raise _CREDENTIALS_EXCEPTION

    user = db.get(User, user_id)
    if user is None:
        raise _CREDENTIALS_EXCEPTION
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Extend ``get_current_user`` to enforce admin-only access.

    Raises
    ------
    HTTP 403
        The authenticated user does not have the ``'admin'`` role.
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required.",
        )
    return current_user
