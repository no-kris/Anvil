"""Reusable FastAPI dependency factories and Annotated dependency aliases."""

import hmac
import time
from collections import defaultdict, deque
from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import APIKeyHeader

from app.core.config import Settings, get_settings
from app.services.item_service import ItemService
from app.services.protocols import ItemRepository

type SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_item_repository(request: Request) -> ItemRepository:
    """Resolve the singleton `ItemRepository` attached to `app.state`.

    Args:
        request: Incoming FastAPI request providing access to `app.state`.

    Returns:
        Active `ItemRepository` implementation configured during startup.
    """
    repo: ItemRepository = request.app.state.item_repository
    return repo


type ItemRepoDep = Annotated[ItemRepository, Depends(get_item_repository)]


def get_item_service(repo: ItemRepoDep) -> ItemService:
    """Construct an `ItemService` wired with the active item repository.

    Args:
        repo: Injected `ItemRepository` singleton.

    Returns:
        Ready-to-use `ItemService` instance.
    """
    return ItemService(repository=repo)


type ItemServiceDep = Annotated[ItemService, Depends(get_item_service)]


def make_api_key_guard(header_name: str = "X-API-Key") -> Callable[..., None]:
    """Create a FastAPI dependency that validates an API key header safely.

    Uses constant-time comparison against `Settings.app_api_key` and registers
    an OpenAPI `APIKeyHeader` security scheme.

    Args:
        header_name: HTTP header expected to carry the API key.

    Returns:
        FastAPI dependency callable suitable for `Depends(...)`.
    """
    api_key_header = APIKeyHeader(name=header_name, auto_error=False)

    def verify_api_key(
        settings: SettingsDep,
        provided_key: Annotated[str | None, Depends(api_key_header)],
    ) -> None:
        """Reject requests with missing or mismatched API keys.

        Args:
            settings: Application settings singleton containing the expected key.
            provided_key: Header value supplied by the client.

        Raises:
            HTTPException: 401 Unauthorized when the key is missing or invalid.
        """
        expected = settings.app_api_key.get_secret_value()
        if not provided_key or not hmac.compare_digest(provided_key, expected):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or missing API key.",
            )

    return verify_api_key


def make_rate_limiter(
    *,
    max_requests: int = 30,
    window_seconds: float = 60.0,
) -> Callable[[Request], None]:
    """Create a per-client sliding-window rate limiter dependency for routes.

    Args:
        max_requests: Maximum permitted requests per client inside the window.
        window_seconds: Duration of the sliding window in seconds.

    Returns:
        FastAPI dependency callable that raises HTTP 429 when exceeded.
    """
    hits: dict[str, deque[float]] = defaultdict(deque)

    def enforce_rate_limit(request: Request) -> None:
        """Check and record the current client request against the rate window.

        Args:
            request: Incoming FastAPI request used to identify the client host.

        Raises:
            HTTPException: 429 Too Many Requests when the client exceeds quota.
        """
        client_id = request.client.host if request.client else "unknown"
        now = time.monotonic()
        bucket = hits[client_id]
        cutoff = now - window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please slow down.",
            )
        bucket.append(now)

    return enforce_rate_limit


type ApiKeyGuardDep = Annotated[None, Depends(make_api_key_guard())]
type WriteRateLimitDep = Annotated[
    None,
    Depends(make_rate_limiter(max_requests=20, window_seconds=60.0)),
]
