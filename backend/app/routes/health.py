from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db, ping
from app.schemas.health import Health

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
def health(db: Annotated[Session, Depends(get_db)]) -> Health:
    """Liveness check used by Docker, the deploy smoke test and the frontend."""
    ping(db)
    return Health(status="ok")
