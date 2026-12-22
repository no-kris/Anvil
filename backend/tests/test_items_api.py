"""Focused behavioral tests for health and items API contracts."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "environment": "test"}
    assert response.headers.get("X-Request-ID")


def test_request_id_sanitization(client: TestClient) -> None:
    valid = client.get("/api/v1/health", headers={"X-Request-ID": "trace-123"})
    assert valid.headers["X-Request-ID"] == "trace-123"

    injected = client.get("/api/v1/health", headers={"X-Request-ID": "bad id\nforged"})
    assert injected.headers["X-Request-ID"] != "bad id\nforged"


def test_item_crud_happy_path(client: TestClient, auth_headers: dict[str, str]) -> None:
    created = client.post(
        "/api/v1/items",
        json={"name": "  Widget  ", "summary": "  Clean architecture  "},
        headers=auth_headers,
    )
    assert created.status_code == 201
    body = created.json()
    assert body["name"] == "Widget"
    assert body["summary"] == "Clean architecture"

    listed = client.get("/api/v1/items")
    assert listed.status_code == 200
    assert listed.json()["total"] == 1

    deleted = client.delete(f"/api/v1/items/{body['id']}", headers=auth_headers)
    assert deleted.status_code == 204
    assert client.get("/api/v1/items").json()["total"] == 0


@pytest.mark.parametrize(
    ("headers", "expected_status"),
    [
        ({}, 401),
        ({"X-API-Key": "WRONG_KEY"}, 401),
    ],
)
def test_write_requires_valid_api_key(
    client: TestClient,
    headers: dict[str, str],
    expected_status: int,
) -> None:
    response = client.post("/api/v1/items", json={"name": "Blocked"}, headers=headers)
    assert response.status_code == expected_status


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "   "},
        {"name": "Valid", "unexpected_field": "forbid"},
    ],
)
def test_create_rejects_invalid_payloads(
    client: TestClient,
    auth_headers: dict[str, str],
    payload: dict[str, str],
) -> None:
    response = client.post("/api/v1/items", json=payload, headers=auth_headers)
    assert response.status_code == 422


def test_delete_missing_item_returns_404(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    response = client.delete("/api/v1/items/nonexistent", headers=auth_headers)
    assert response.status_code == 404
