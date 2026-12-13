"""
seed.py — Seeds the database with an admin user on first startup.

Run automatically by entrypoint.sh after Alembic migrations.
Safe to run multiple times: skips if the admin user already exists.
"""

import sys

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User


def seed() -> None:
    """Create the admin user if it does not already exist."""
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == settings.admin_email.lower()).first()
        if existing:
            print(f"seed.py: admin user '{settings.admin_email}' already exists — skipping.")
            return

        admin = User(
            email=settings.admin_email.lower(),
            name=settings.admin_name,
            hashed_password=hash_password(settings.admin_password),
            role="admin",
        )
        db.add(admin)
        db.commit()
        print(f"seed.py: admin user '{settings.admin_email}' created successfully.")
    except Exception as exc:
        db.rollback()
        print(f"seed.py: ERROR — {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    seed()
    sys.exit(0)
