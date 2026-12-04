"""Test setup: a real temporary SQLite database, migrated with Alembic.

Tests exercise the API through FastAPI's TestClient and check behavior, not
implementation. Every test starts with empty tables.
"""

import os
import tempfile
from pathlib import Path

# Must be set before the app is imported, since the engine is created at import time.
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ.setdefault("LOG_FORMAT", "console")
os.environ["ADMIN_PASSWORD"] = "admin-test-password"

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def migrated_db():
    config = Config(str(Path(__file__).parent.parent / "alembic.ini"))
    config.attributes["skip_logging"] = True
    command.upgrade(config, "head")
    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
    with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())
