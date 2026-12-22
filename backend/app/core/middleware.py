"""Request correlation ID and safe structured HTTP logging middleware."""

from __future__ import annotations

import logging
import re
import time
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from starlette.middleware.base import RequestResponseEndpoint

logger = logging.getLogger("app.http")

REQUEST_ID_HEADER = "X-Request-ID"
SAFE_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def _sanitize_request_id(raw_value: str | None) -> str:
    """Validate an incoming request ID or mint a new safe correlation ID.

    Rejects newlines/control characters to prevent log injection.

    Args:
        raw_value: Optional client-supplied `X-Request-ID` header value.

    Returns:
        Sanitized correlation ID string suitable for logs and response headers.
    """
    if raw_value and SAFE_REQUEST_ID_RE.fullmatch(raw_value):
        return raw_value
    return uuid4().hex[:16]


def register_request_logging_middleware(app: FastAPI) -> None:
    """Attach correlation-ID and safe structured request logging middleware.

    Logs method, path, status code, and latency in milliseconds without ever
    logging sensitive headers (`Authorization`, `X-API-Key`) or request bodies.

    Args:
        app: FastAPI application instance being configured.

    Returns:
        None.
    """

    @app.middleware("http")
    async def log_requests(
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        """Bind `X-Request-ID` to the request lifecycle and emit a structured log.

        Args:
            request: Incoming HTTP request.
            call_next: Next ASGI handler in the middleware chain.

        Returns:
            HTTP response with `X-Request-ID` header attached.
        """
        request_id = _sanitize_request_id(request.headers.get(REQUEST_ID_HEADER))
        request.state.request_id = request_id
        started = time.perf_counter()

        response = await call_next(request)
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        response.headers[REQUEST_ID_HEADER] = request_id

        logger.info(
            "http_request request_id=%s method=%s path=%s status=%d duration_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )
        return response
