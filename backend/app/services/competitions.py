"""Competition rules: creating the bracket, viewing, and passphrase-protected edits."""

import secrets
from datetime import UTC, datetime

import structlog
from sqlalchemy.orm import Session

from app.models import Competition, Match
from app.repositories import competitions as repo
from app.schemas.competition import CompetitionCreate, CompetitionUpdate, MatchUpdate
from app.services.errors import NotFoundError, WrongPassphraseError
from app.services.passphrase import hash_passphrase, verify_passphrase

log = structlog.get_logger()

LIST_LIMIT = 200


def bracket_matches(size: int) -> list[Match]:
    """All empty matches of a bracket: size/2 in the first round, halving up to the final."""
    matches = []
    round_, count = 0, size // 2
    while count >= 1:
        matches += [Match(round=round_, position=p) for p in range(count)]
        round_, count = round_ + 1, count // 2
    return matches


def _new_public_id(db: Session) -> str:
    while True:
        public_id = secrets.token_urlsafe(6)
        if not repo.public_id_exists(db, public_id):
            return public_id


def create(db: Session, data: CompetitionCreate) -> Competition:
    competition = Competition(
        public_id=_new_public_id(db),
        title=data.title,
        size=data.size,
        doubles=data.doubles,
        rules=data.rules,
        passphrase_hash=hash_passphrase(data.passphrase),
        matches=bracket_matches(data.size),
    )
    repo.add(db, competition)
    db.commit()
    log.info(
        "competition_created",
        public_id=competition.public_id,
        size=competition.size,
        doubles=competition.doubles,
    )
    return competition


def list_recent(db: Session) -> list[Competition]:
    return repo.list_recent(db, LIST_LIMIT)


def get(db: Session, public_id: str) -> Competition:
    competition = repo.get_by_public_id(db, public_id)
    if competition is None:
        raise NotFoundError
    return competition


def get_for_edit(db: Session, public_id: str, passphrase: str | None) -> Competition:
    competition = get(db, public_id)
    if not passphrase or not verify_passphrase(passphrase, competition.passphrase_hash):
        raise WrongPassphraseError
    return competition


def update(
    db: Session, public_id: str, passphrase: str | None, data: CompetitionUpdate
) -> Competition:
    competition = get_for_edit(db, public_id, passphrase)
    for field, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(competition, field, value)
    db.commit()
    return competition


def update_match(
    db: Session, public_id: str, passphrase: str | None, match_id: int, data: MatchUpdate
) -> Match:
    competition = get_for_edit(db, public_id, passphrase)
    match = repo.get_match(db, competition.id, match_id)
    if match is None:
        raise NotFoundError
    # Only the fields sent are written, so two people editing different boxes of the same
    # bracket never overwrite each other.
    for field, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(match, field, value)
    competition.updated_at = datetime.now(UTC)  # a match edit also bumps the competition
    db.commit()
    return match


def delete(db: Session, public_id: str, passphrase: str | None) -> None:
    competition = get_for_edit(db, public_id, passphrase)
    repo.delete(db, competition)
    db.commit()
    log.info("competition_deleted", public_id=public_id)
