"""Pydantic v2 API schemas — single source of truth for frontend TypeScript types."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

type ItemName = Annotated[str, Field(min_length=1, max_length=100, description="Item display name")]
type ItemSummary = Annotated[
    str,
    Field(max_length=280, description="Optional short description"),
]


class HealthResponse(BaseModel):
    """Health check payload returned by `GET /api/v1/health`."""

    status: Literal["ok"] = "ok"
    environment: str


class ItemCreate(BaseModel):
    """Validated request payload for creating a new item."""

    model_config = ConfigDict(extra="forbid")

    name: ItemName
    summary: ItemSummary = ""


class ItemRead(BaseModel):
    """Serialized item returned by API endpoints."""

    id: str
    name: str
    summary: str
    created_at: datetime


class ItemListResponse(BaseModel):
    """Collection envelope returned when listing items."""

    items: list[ItemRead]
    total: Annotated[int, Field(ge=0)]
