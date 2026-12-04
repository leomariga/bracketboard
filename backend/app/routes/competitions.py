from typing import Annotated

from fastapi import APIRouter, Depends, Header, Response, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.competition import (
    CompetitionCreate,
    CompetitionDetail,
    CompetitionSummary,
    CompetitionUpdate,
    MatchOut,
    MatchUpdate,
    Unlock,
)
from app.services import competitions as service

router = APIRouter(prefix="/competitions", tags=["competitions"])

Db = Annotated[Session, Depends(get_db)]
# Editing requires the competition's passphrase in this header.
PassphraseHeader = Annotated[str | None, Header(alias="X-Passphrase")]


@router.get("")
def list_competitions(db: Db) -> list[CompetitionSummary]:
    """Most recently updated competitions first."""
    return service.list_recent(db)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_competition(data: CompetitionCreate, db: Db) -> CompetitionDetail:
    return service.create(db, data)


@router.get("/{public_id}")
def get_competition(public_id: str, db: Db) -> CompetitionDetail:
    return service.get(db, public_id)


@router.post("/{public_id}/unlock", status_code=status.HTTP_204_NO_CONTENT)
def unlock_competition(public_id: str, data: Unlock, db: Db) -> Response:
    """Check a passphrase: 204 if it can edit the competition, 403 otherwise."""
    service.get_for_edit(db, public_id, data.passphrase)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/{public_id}")
def update_competition(
    public_id: str, data: CompetitionUpdate, db: Db, passphrase: PassphraseHeader = None
) -> CompetitionSummary:
    return service.update(db, public_id, passphrase, data)


@router.patch("/{public_id}/matches/{match_id}")
def update_match(
    public_id: str, match_id: int, data: MatchUpdate, db: Db, passphrase: PassphraseHeader = None
) -> MatchOut:
    return service.update_match(db, public_id, passphrase, match_id, data)


@router.delete("/{public_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_competition(public_id: str, db: Db, passphrase: PassphraseHeader = None) -> Response:
    service.delete(db, public_id, passphrase)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
