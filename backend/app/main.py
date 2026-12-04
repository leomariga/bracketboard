"""FastAPI entry point: the API under /api and, in production, the built Vue app."""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm.exc import StaleDataError

from app.core.config import settings
from app.core.logging import add_request_logging, configure_logging
from app.routes import admin, competitions, health
from app.services.errors import (
    AdminDisabledError,
    NotFoundError,
    WrongAdminPasswordError,
    WrongPassphraseError,
)

configure_logging()

app = FastAPI(
    title="bracketboard",
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    redoc_url=None,
)
add_request_logging(app)

# One router per feature, all under /api.
app.include_router(health.router, prefix="/api")
app.include_router(competitions.router, prefix="/api")
app.include_router(admin.router, prefix="/api")


@app.exception_handler(NotFoundError)
def not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse({"detail": "Not found"}, status_code=404)


@app.exception_handler(AdminDisabledError)
def admin_disabled(request: Request, exc: AdminDisabledError) -> JSONResponse:
    return JSONResponse({"detail": "The admin page is disabled (ADMIN_PASSWORD not set)"}, 404)


@app.exception_handler(WrongAdminPasswordError)
def wrong_admin_password(request: Request, exc: WrongAdminPasswordError) -> JSONResponse:
    return JSONResponse({"detail": "Wrong admin password"}, status_code=403)


@app.exception_handler(WrongPassphraseError)
def wrong_passphrase(request: Request, exc: WrongPassphraseError) -> JSONResponse:
    return JSONResponse({"detail": "Wrong passphrase"}, status_code=403)


@app.exception_handler(StaleDataError)
def stale_data(request: Request, exc: StaleDataError) -> JSONResponse:
    """A versioned record changed since it was read: ask the client to reload."""
    return JSONResponse(
        {"detail": "This record was changed by someone else. Reload and try again."},
        status_code=409,
    )


if settings.static_dir and Path(settings.static_dir).is_dir():
    static = Path(settings.static_dir)
    app.mount("/assets", StaticFiles(directory=static / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str) -> FileResponse:
        """Serve static files, falling back to index.html for client-side routes."""
        if path.startswith("api/"):
            raise HTTPException(status_code=404)
        file = (static / path).resolve()
        if path and file.is_file() and file.is_relative_to(static.resolve()):
            return FileResponse(file)
        return FileResponse(static / "index.html")
