"""
config.py — Application settings loaded from environment variables.

Uses pydantic-settings so every value is typed and validated at startup.
"""

from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configuration values, sourced from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        env_ignore_empty=True,
    )

    # ── PostgreSQL ─────────────────────────────────────────────────────────────
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_db: str = "ticketdb"
    test_postgres_db: str = "ticketdb_test"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def test_database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.test_postgres_db}"
        )

    # ── JWT ────────────────────────────────────────────────────────────────────
    secret_key: str = "change_me_to_a_long_random_secret"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # ── Admin seed ─────────────────────────────────────────────────────────────
    admin_email: str = "admin@example.com"
    admin_password: str = "Admin@1234"
    admin_name: str = "Admin"

    # ── CORS ───────────────────────────────────────────────────────────────────
    # Stored as a plain string — never a List — so pydantic-settings never
    # attempts JSON decoding on this field.
    cors_origins: str = "http://localhost:5173,http://localhost:80"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _coerce_cors(cls, v: object) -> str:
        """
        Ensure cors_origins is always a non-empty string.

        If Docker or the shell passes an empty string, fall back to the
        safe default rather than crashing.
        """
        if not v or str(v).strip() == "":
            return "http://localhost:5173,http://localhost:80"
        return str(v)

    @property
    def cors_origins_list(self) -> List[str]:
        """Split comma-separated CORS origins into a list."""
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    # ── App ────────────────────────────────────────────────────────────────────
    backend_port: int = 8000


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance (singleton)."""
    return Settings()


# Module-level singleton for convenience imports
settings = get_settings()
