"""
repositories/user_repository.py — Data-access layer for the User model.

All database I/O for users lives here. Services call this layer and
never query the DB directly.

Design notes
------------
- Uses SQLAlchemy 2-style ``select()`` statements rather than the legacy
  ``.query()`` API so the codebase is consistent across all repositories.
- ``flush()`` after inserts assigns the server-generated id within the
  current transaction without issuing a full COMMIT, which keeps test
  rollback isolation intact.
"""

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """CRUD operations for the ``users`` table."""

    def __init__(self, db: Session) -> None:
        self._db = db

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------

    def get_by_id(self, user_id: str) -> User | None:
        """Return the user with *user_id*, or ``None`` if not found."""
        return self._db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        """
        Return the user whose email matches *email* (lowercased), or ``None``.

        Email comparison is always case-insensitive because we store
        addresses in lowercase on write.
        """
        stmt = select(User).where(User.email == email.strip().lower())
        return self._db.execute(stmt).scalars().first()

    def email_exists(self, email: str) -> bool:
        """
        Return ``True`` if a user with *email* already exists.

        Uses an ``EXISTS`` sub-query so the DB only returns a boolean
        rather than fetching the full row.
        """
        stmt = select(exists().where(User.email == email.strip().lower()))
        return bool(self._db.execute(stmt).scalar())

    # ------------------------------------------------------------------
    # Writes
    # ------------------------------------------------------------------

    def create(
        self,
        email: str,
        name: str,
        hashed_password: str,
        role: str = "user",
    ) -> User:
        """
        Persist a new user and return the flushed instance.

        Parameters
        ----------
        email:
            Unique email address. Stored in lowercase.
        name:
            Display name. Leading/trailing whitespace is stripped.
        hashed_password:
            bcrypt hash produced by ``security.hash_password``.
            **Never** pass a plain-text password here.
        role:
            ``'user'`` (default) or ``'admin'``.

        Returns
        -------
        User
            The newly persisted ORM instance with its ``id`` assigned.
        """
        user = User(
            email=email.strip().lower(),
            name=name.strip(),
            hashed_password=hashed_password,
            role=role,
        )
        self._db.add(user)
        self._db.flush()    # assigns id inside the current transaction
        self._db.refresh(user)
        return user
