"""
seed.py — Seeds the database with an admin user on first startup.

Run automatically by entrypoint.sh after Alembic migrations.
Safe to run multiple times: skips if the admin user already exists.
"""

# Full implementation added in Commit 20 (after models + auth are in place).
# This placeholder ensures entrypoint.sh does not error during early commits.

import sys


def seed() -> None:
    """Seed admin user. No-op until models are available."""
    print("seed.py: models not yet available — skipping seed (placeholder).")


if __name__ == "__main__":
    seed()
    sys.exit(0)
