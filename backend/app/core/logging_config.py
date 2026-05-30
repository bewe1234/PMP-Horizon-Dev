"""
logging_config.py
Konfigurasi structured logging untuk PMP Horizon backend.

Format log:
  [LEVEL] YYYY-MM-DDTHH:MM:SS.fff | logger_name | message
  extra fields: endpoint, user_id, method, status_code, duration_ms, error

Gunakan:
  from app.core.logging_config import get_logger
  logger = get_logger(__name__)
  logger.info("User login", extra={"user_id": str(user.id), "endpoint": "/auth/login"})
"""

import logging
import sys
import time
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

# ── Format ────────────────────────────────────────────────────────────────────
_LOG_FORMAT = "%(levelname)-8s %(asctime)s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%dT%H:%M:%S"

_initialized = False


def setup_logging(level: str = "INFO") -> None:
    """Initialize root logger. Idempotent — call once from app startup."""
    global _initialized
    if _initialized:
        return

    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Remove existing handlers to avoid duplicate output
    root.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT))
    root.addHandler(handler)

    # Quiet noisy third-party loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.INFO if level.upper() == "DEBUG" else logging.WARNING
    )
    logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)
    logging.getLogger("celery").setLevel(logging.INFO)

    _initialized = True


def get_logger(name: str) -> logging.Logger:
    """Return a named logger. Use module __name__ as name."""
    return logging.getLogger(name)


# ── Request logging middleware ─────────────────────────────────────────────────

_req_logger = logging.getLogger("pmp.request")

_SKIP_PATHS = {"/health", "/docs", "/redoc", "/openapi.json", "/favicon.ico"}


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Log every API request with:
      method, path, status_code, duration_ms, user_id (from token if present).
    Skips health / docs endpoints.
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        if request.url.path in _SKIP_PATHS:
            return await call_next(request)

        start = time.perf_counter()

        # Extract user from token header (best-effort, no DB hit here)
        auth = request.headers.get("Authorization", "")
        user_hint = "anonymous"
        if auth.startswith("Bearer "):
            try:
                from app.core.security import verify_token
                uid = verify_token(auth[7:])
                if uid:
                    user_hint = uid[:8] + "…"
            except Exception:
                pass

        response = await call_next(request)

        duration_ms = round((time.perf_counter() - start) * 1000, 1)
        status = response.status_code
        method = request.method
        path = request.url.path

        level = logging.WARNING if status >= 400 else logging.INFO
        _req_logger.log(
            level,
            "%s %s → %d  %.1fms  user=%s",
            method, path, status, duration_ms, user_hint,
        )
        return response
