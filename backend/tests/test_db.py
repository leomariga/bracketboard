"""The database serializes concurrent writes, so read-modify-write cycles lose no updates."""

from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import text

from app.core.db import SessionLocal, engine


def test_concurrent_read_modify_write_loses_no_updates():
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE counter (id INTEGER PRIMARY KEY, value INTEGER)"))
        conn.execute(text("INSERT INTO counter VALUES (1, 0)"))

    def increment(_):
        with SessionLocal() as db:
            value = db.execute(text("SELECT value FROM counter WHERE id = 1")).scalar_one()
            db.execute(text("UPDATE counter SET value = :v WHERE id = 1"), {"v": value + 1})
            db.commit()

    try:
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(increment, range(50)))
        with engine.connect() as conn:
            assert conn.execute(text("SELECT value FROM counter")).scalar_one() == 50
    finally:
        with engine.begin() as conn:
            conn.execute(text("DROP TABLE counter"))
