"""Structured logging: readable console output in development, JSON in production.

Every API request is logged once with method, path, status, duration, client IP and a
request ID; static files are not logged. The request ID is bound to all logs emitted
while handling the request and returned in the X-Request-ID response header.
"""

import logging
import time
import uuid

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.config import settings

log = structlog.get_logger()


def configure_logging() -> None:
    shared = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
    ]
    renderer = (
        structlog.processors.JSONRenderer()
        if settings.log_format == "json"
        else structlog.dev.ConsoleRenderer()
    )
    structlog.configure(
        processors=[*shared, structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    handler = logging.StreamHandler()
    handler.setFormatter(
        structlog.stdlib.ProcessorFormatter(
            foreign_pre_chain=shared,
            processors=[
                structlog.stdlib.ProcessorFormatter.remove_processors_meta,
                structlog.processors.format_exc_info,
                renderer,
            ],
        )
    )
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(settings.log_level)
    # Route uvicorn's own loggers through the root handler.
    for name in ("uvicorn", "uvicorn.error"):
        logging.getLogger(name).handlers = []
        logging.getLogger(name).propagate = True


def add_request_logging(app: FastAPI) -> None:
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        request_id = request.headers.get("x-request-id") or uuid.uuid4().hex
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            log.exception("unhandled_error", method=request.method, path=request.url.path)
            response = JSONResponse(
                {"detail": "Internal server error", "request_id": request_id}, status_code=500
            )
        duration_ms = round((time.perf_counter() - start) * 1000, 1)
        path = request.url.path
        if path.startswith("/api/") or response.status_code >= 500:
            # Health checks run every 30s; keep them out of the INFO logs.
            level = logging.DEBUG if path == "/api/health" else logging.INFO
            log.log(
                level,
                "request",
                method=request.method,
                path=path,
                status=response.status_code,
                duration_ms=duration_ms,
                # Real client IP behind a reverse proxy: uvicorn runs with --proxy-headers.
                client_ip=request.client.host if request.client else None,
            )
        response.headers["X-Request-ID"] = request_id
        return response
