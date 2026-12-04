from typing import Annotated

from fastapi import APIRouter, Depends, Header, Response, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.competition import AdminLogin, AdminStatus, CompetitionSummary
from app.services import admin as service

router = APIRouter(prefix="/admin", tags=["admin"])

Db = Annotated[Session, Depends(get_db)]
# Admin calls send ADMIN_PASSWORD in this header.
AdminHeader = Annotated[str | None, Header(alias="X-Admin-Password")]


@router.get("")
def admin_status() -> AdminStatus:
    """Whether the admin page is enabled (ADMIN_PASSWORD is set)."""
    return AdminStatus(enabled=service.is_enabled())


@router.post("/login", status_code=status.HTTP_204_NO_CONTENT)
def admin_login(data: AdminLogin) -> Response:
    """204 if the admin password is right, 403 if wrong, 404 if the admin is disabled."""
    service.check_password(data.password)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/competitions")
def admin_list(db: Db, password: AdminHeader = None) -> list[CompetitionSummary]:
    return service.list_competitions(db, password)


@router.delete("/competitions/{public_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete(public_id: str, db: Db, password: AdminHeader = None) -> Response:
    service.delete_competition(db, password, public_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/competitions")
def admin_delete_all(db: Db, password: AdminHeader = None) -> dict[str, int]:
    """Delete every competition. Returns how many were deleted."""
    return {"deleted": service.delete_all(db, password)}
