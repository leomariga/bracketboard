"""Admin actions, allowed with the ADMIN_PASSWORD from the environment."""

import hmac

import structlog
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import Competition
from app.repositories import competitions as repo
from app.services.errors import AdminDisabledError, NotFoundError, WrongAdminPasswordError

log = structlog.get_logger()


def is_enabled() -> bool:
    return settings.admin_password is not None


def check_password(password: str | None) -> None:
    if not is_enabled():
        raise AdminDisabledError
    if not password or not hmac.compare_digest(password.encode(), settings.admin_password.encode()):
        raise WrongAdminPasswordError


def list_competitions(db: Session, password: str | None) -> list[Competition]:
    check_password(password)
    return repo.list_all(db)


def delete_competition(db: Session, password: str | None, public_id: str) -> None:
    check_password(password)
    competition = repo.get_by_public_id(db, public_id)
    if competition is None:
        raise NotFoundError
    repo.delete(db, competition)
    db.commit()
    log.info("admin_deleted_competition", public_id=public_id)


def delete_all(db: Session, password: str | None) -> int:
    check_password(password)
    count = repo.delete_all(db)
    db.commit()
    log.warning("admin_deleted_all_competitions", count=count)
    return count
