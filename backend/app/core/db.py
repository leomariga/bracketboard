"""Database engine, sessions and declarative base (the low-level database layer).

Concurrency rules:

- SQLite runs in WAL mode with a busy timeout, and every transaction starts with
  BEGIN IMMEDIATE: write transactions run one at a time and a second one waits for the
  first to finish instead of failing or overwriting it. Readers are never blocked.
- One session per request (`get_db`). Services commit; repositories never do. An
  uncommitted session is rolled back when the request ends.
- Records edited by several users carry a version column; a stale update raises
  `StaleDataError`, which the API returns as 409 Conflict.
"""

from collections.abc import Iterator

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

is_sqlite = settings.database_url.startswith("sqlite")

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if is_sqlite else {},
)

if is_sqlite:

    @event.listens_for(engine, "connect")
    def _configure_sqlite(dbapi_connection, _record) -> None:
        # Let SQLAlchemy emit BEGIN itself (see _begin_immediate).
        dbapi_connection.isolation_level = None
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")  # readers don't block the writer
        cursor.execute("PRAGMA busy_timeout=5000")  # wait up to 5 s for the write lock
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.close()

    @event.listens_for(engine, "begin")
    def _begin_immediate(connection) -> None:
        # Take the write lock at the start of the transaction, so a read-modify-write
        # never works on data that another transaction is about to change.
        connection.exec_driver_sql("BEGIN IMMEDIATE")


SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Iterator[Session]:
    """FastAPI dependency: one session per request, rolled back if not committed."""
    with SessionLocal() as session:
        yield session


def ping(session: Session) -> None:
    """Fail if the database cannot be reached."""
    session.execute(text("SELECT 1"))
