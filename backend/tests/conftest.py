"""Shared pytest fixtures for fast, isolated backend tests."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import create_app
from app.repositories.in_memory_item_repo import InMemoryItemRepository

DUMMY_TEST_API_KEY = "DUMMY_TEST_API_KEY"


@pytest.fixture()
def test_settings() -> Settings:
    """Provide isolated test settings using dummy API credentials.

    Returns:
        `Settings` instance configured with dummy keys and test environment.
    """
    return Settings(
        app_env="test",
        app_api_key=DUMMY_TEST_API_KEY,  # type: ignore[arg-type]
    )


@pytest.fixture()
def client(test_settings: Settings) -> Iterator[TestClient]:
    """Create an isolated `TestClient` backed by an empty in-memory repository.

    Args:
        test_settings: Isolated test configuration fixture.

    Returns:
        Context-managed FastAPI `TestClient`.
    """
    app = create_app(settings=test_settings, item_repository=InMemoryItemRepository())
    app.dependency_overrides[get_settings] = lambda: test_settings
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def auth_headers() -> dict[str, str]:
    """Return valid dummy API key headers for authenticated write requests.

    Returns:
        Header dictionary containing the test dummy API key.
    """
    return {"X-API-Key": DUMMY_TEST_API_KEY}
