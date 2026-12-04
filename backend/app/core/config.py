"""Application settings, read from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str = os.environ.get("DATABASE_URL", "sqlite:///./.data/dev.db")
    static_dir: str | None = os.environ.get("STATIC_DIR")
    log_format: str = os.environ.get("LOG_FORMAT", "console")  # "console" or "json"
    log_level: str = os.environ.get("LOG_LEVEL", "INFO")
    # Enables the admin page (/admin) when set.
    admin_password: str | None = os.environ.get("ADMIN_PASSWORD") or None


settings = Settings()
