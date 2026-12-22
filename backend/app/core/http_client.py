"""Safe outbound HTTP client with rate limiting, caching, and bounded retries."""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import httpx
from pydantic import SecretStr

from app.core.config import Settings

logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})


@dataclass(slots=True)
class _CacheEntry:
    """Internal TTL cache record storing a JSON payload and expiry timestamp."""

    value: Any
    expires_at: float


class TokenBucketLimiter:
    """Async token-bucket rate limiter that prevents spamming external APIs.

    Args:
        rate_per_sec: Sustained request rate allowed per second.
        capacity: Maximum burst tokens available immediately.
        clock: Monotonic clock function (injectable for deterministic tests).
    """

    def __init__(
        self,
        rate_per_sec: float,
        capacity: float = 1.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Initialize the limiter with refill rate and burst capacity.

        Args:
            rate_per_sec: Requests permitted per second.
            capacity: Burst capacity in tokens (minimum 1.0).
            clock: Monotonic timestamp provider.
        """
        self._rate = max(rate_per_sec, 0.01)
        self._capacity = max(capacity, 1.0)
        self._tokens = self._capacity
        self._clock = clock
        self._last_refill = clock()
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        """Wait until one request token is available, then consume it.

        Returns:
            None once the caller is cleared to issue a request.
        """
        while True:
            async with self._lock:
                now = self._clock()
                elapsed = max(0.0, now - self._last_refill)
                self._tokens = min(self._capacity, self._tokens + elapsed * self._rate)
                self._last_refill = now
                if self._tokens >= 1.0:
                    self._tokens -= 1.0
                    return
                wait_seconds = (1.0 - self._tokens) / self._rate
            await asyncio.sleep(wait_seconds)


class SafeExternalClient:
    """Guarded async HTTP wrapper for external APIs.

    Combines explicit timeouts, concurrency limiting, token-bucket throttling,
    TTL caching for idempotent GET calls, and bounded exponential backoff.
    """

    def __init__(
        self,
        client: httpx.AsyncClient,
        api_key: SecretStr,
        *,
        max_concurrency: int = 4,
        rate_limit_per_sec: float = 2.0,
        cache_ttl_seconds: float = 60.0,
        max_retries: int = 2,
        backoff_base_seconds: float = 0.25,
    ) -> None:
        """Configure a guarded external HTTP client around a shared `AsyncClient`.

        Args:
            client: Shared `httpx.AsyncClient` managed by application lifespan.
            api_key: Secret API credential sent via header (never logged).
            max_concurrency: Maximum simultaneous in-flight external calls.
            rate_limit_per_sec: Maximum sustained outbound requests per second.
            cache_ttl_seconds: TTL in seconds for cached idempotent GET payloads.
            max_retries: Retry cap for transient 429/5xx/network failures.
            backoff_base_seconds: Initial delay before exponential retry backoff.
        """
        self._client = client
        self._api_key = api_key
        self._semaphore = asyncio.Semaphore(max_concurrency)
        self._limiter = TokenBucketLimiter(rate_per_sec=rate_limit_per_sec)
        self._cache_ttl = cache_ttl_seconds
        self._max_retries = max_retries
        self._backoff_base = backoff_base_seconds
        self._cache: dict[str, _CacheEntry] = {}

    async def get_json(self, path: str, *, use_cache: bool = True) -> Any:
        """Fetch a JSON resource via GET with caching, throttling, and safe retries.

        Args:
            path: Relative endpoint path on the configured external base URL.
            use_cache: When True, serve unexpired cached responses without hitting
                the remote API.

        Returns:
            Parsed JSON payload returned by the upstream API.

        Raises:
            httpx.HTTPError: If the request fails after exhausting bounded retries.
        """
        now = time.monotonic()
        if use_cache:
            cached = self._cache.get(path)
            if cached is not None and cached.expires_at > now:
                return cached.value

        headers = {"Authorization": f"Bearer {self._api_key.get_secret_value()}"}
        payload = await self._request_with_retry(path, headers)

        if use_cache:
            expires_at = time.monotonic() + self._cache_ttl
            self._cache[path] = _CacheEntry(value=payload, expires_at=expires_at)
        return payload

    async def _request_with_retry(self, path: str, headers: dict[str, str]) -> Any:
        """Execute a throttled GET request with bounded exponential backoff.

        Args:
            path: Relative endpoint path.
            headers: Outbound request headers including credentials.

        Returns:
            Decoded JSON response body.

        Raises:
            httpx.HTTPError: Propagated on non-retryable or exhausted errors.
        """
        for attempt in range(self._max_retries + 1):
            await self._limiter.acquire()
            try:
                async with self._semaphore:
                    response = await self._client.get(path, headers=headers)
                if response.status_code in RETRYABLE_STATUS_CODES and attempt < self._max_retries:
                    delay = self._backoff_base * (2**attempt)
                    logger.warning(
                        "Transient upstream status %s on %s; retrying",
                        response.status_code,
                        path,
                    )
                    await asyncio.sleep(delay)
                    continue
                response.raise_for_status()
                return response.json()
            except httpx.TransportError:
                if attempt >= self._max_retries:
                    raise
                await asyncio.sleep(self._backoff_base * (2**attempt))
        raise RuntimeError("Unreachable retry state")  # pragma: no cover


def create_external_http_client(
    settings: Settings,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> tuple[httpx.AsyncClient, SafeExternalClient]:
    """Factory creating the underlying `httpx.AsyncClient` and guarded wrapper.

    Args:
        settings: Application configuration singleton.
        transport: Optional custom transport (e.g. `httpx.MockTransport` in tests).

    Returns:
        Tuple of `(raw_client, safe_client)` so lifespan can close `raw_client`.
    """
    raw_client = httpx.AsyncClient(
        base_url=settings.external_api_base_url,
        timeout=httpx.Timeout(settings.external_timeout_seconds),
        transport=transport,
    )
    safe_client = SafeExternalClient(
        client=raw_client,
        api_key=settings.external_api_key,
        max_concurrency=settings.external_max_concurrency,
        rate_limit_per_sec=settings.external_rate_limit_per_sec,
        cache_ttl_seconds=settings.external_cache_ttl_seconds,
        max_retries=settings.external_max_retries,
    )
    return raw_client, safe_client
