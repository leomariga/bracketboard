from sqlalchemy import delete as sql_delete
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Competition, Match


def list_all(db: Session) -> list[Competition]:
    return list(db.scalars(select(Competition).order_by(Competition.updated_at.desc())))


def list_recent(db: Session, limit: int) -> list[Competition]:
    query = select(Competition).order_by(Competition.updated_at.desc()).limit(limit)
    return list(db.scalars(query))


def get_by_public_id(db: Session, public_id: str) -> Competition | None:
    return db.scalar(select(Competition).where(Competition.public_id == public_id))


def public_id_exists(db: Session, public_id: str) -> bool:
    return db.scalar(select(Competition.id).where(Competition.public_id == public_id)) is not None


def add(db: Session, competition: Competition) -> None:
    db.add(competition)


def delete(db: Session, competition: Competition) -> None:
    db.delete(competition)


def get_match(db: Session, competition_id: int, match_id: int) -> Match | None:
    return db.scalar(
        select(Match).where(Match.id == match_id, Match.competition_id == competition_id)
    )


def delete_all(db: Session) -> int:
    """Delete every competition and its matches; return how many competitions there were."""
    count = len(list(db.scalars(select(Competition.id))))
    db.execute(sql_delete(Match))
    db.execute(sql_delete(Competition))
    return count
