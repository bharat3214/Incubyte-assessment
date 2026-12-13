"""
repositories/user_repository.py — Data-access layer for the User model.

All database I/O for users lives here. Services call this layer;
they never query the DB directly.
"""

from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """CRUD operations for the users table."""

    def __init__(self, db: Session) -> None:
        self._db = db

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------

    def get_by_id(self, user_id: str) -> User | None:
        """Return the user with *user_id*, or None if not found."""
        return self._db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        """Return the user whose email matches *email* (case-insensitive), or None."""
        return (
            self._db.query(User)
            .filter(User.email == email.lower())
            .first()
        )

    def email_exists(self, email: str) -> bool:
        """Return True if any user has this email address."""
        return self.get_by_email(email) is not None

    # ------------------------------------------------------------------
    # Writes
    # ------------------------------------------------------------------

    def create(self, email: str, name: str, hashed_password: str, role: str = "user") -> User:
        """
        Persist a new user and return the saved instance.

        Parameters
        ----------
        email:            Unique email address (stored lowercased).
        name:             Display name.
        hashed_password:  bcrypt hash — never the plain-text password.
        role:             'user' (default) or 'admin'.
        """
        user = User(
            email=email.lower(),
            name=name,
            hashed_password=hashed_password,
            role=role,
        )
        self._db.add(user)
        self._db.flush()   # assigns id without committing the transaction
        self._db.refresh(user)
        return user
