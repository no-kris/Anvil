"""Behavioral tests for `SafeExternalClient` caching, retries, and secret safety."""

from __future__ import annotations

import httpx
import pytest
from pydantic import SecretStr

from app.core.http_client import SafeExternalClient


async def test_caches_idempotent_get_to_avoid_api_spam() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        assert request.headers["Authorization"] == "Bearer DUMMY_EXTERNAL_KEY"
        return httpx.Response(200, json={"ok": True})

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(
        base_url="https://api.example.invalid",
        transport=transport,
    ) as raw:
        safe = SafeExternalClient(
            raw,
            api_key=SecretStr("DUMMY_EXTERNAL_KEY"),
            rate_limit_per_sec=100.0,
            cache_ttl_seconds=30.0,
        )
        first = await safe.get_json("/status")
        second = await safe.get_json("/status")

    assert first == second == {"ok": True}
    assert calls == 1


async def test_retries_transient_503_then_succeeds() -> None:
    attempts = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        if attempts < 2:
            return httpx.Response(503, json={"error": "busy"})
        return httpx.Response(200, json={"recovered": True})

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(
        base_url="https://api.example.invalid",
        transport=transport,
    ) as raw:
        safe = SafeExternalClient(
            raw,
            api_key=SecretStr("DUMMY_EXTERNAL_KEY"),
            rate_limit_per_sec=100.0,
            max_retries=2,
            backoff_base_seconds=0.01,
        )
        result = await safe.get_json("/flaky", use_cache=False)

    assert result == {"recovered": True}
    assert attempts == 2


async def test_does_not_retry_client_400_errors() -> None:
    attempts = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        return httpx.Response(400, json={"error": "bad request"})

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(
        base_url="https://api.example.invalid",
        transport=transport,
    ) as raw:
        safe = SafeExternalClient(
            raw,
            api_key=SecretStr("DUMMY_EXTERNAL_KEY"),
            rate_limit_per_sec=100.0,
            max_retries=3,
            backoff_base_seconds=0.01,
        )
        with pytest.raises(httpx.HTTPStatusError):
            await safe.get_json("/bad", use_cache=False)

    assert attempts == 1
