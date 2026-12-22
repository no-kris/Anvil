"""Thread-safe in-memory implementation of `ItemRepository` for starter/testing use."""

from __future__ import annotations

from datetime import UTC, datetime
from threading import Lock
from uuid import uuid4

from app.schemas.item import ItemCreate, ItemRead


class InMemoryItemRepository:
    """In-memory item store satisfying `ItemRepository` without external DB setup.

    Swap this class for a database-backed repository in `create_app()` without
    changing routes or services.
    """

    def __init__(self, seed_items: list[ItemCreate] | None = None) -> None:
        """Initialize the repository with optional seed items.

        Args:
            seed_items: Optional list of initial items to pre-populate.
        """
        self._lock = Lock()
        self._items: dict[str, ItemRead] = {}
        for payload in seed_items or []:
            self.add(payload)

    def list_all(self) -> list[ItemRead]:
        """Return a snapshot list of all stored items.

        Returns:
            List of `ItemRead` records in insertion order.
        """
        with self._lock:
            return list(self._items.values())

    def get_by_id(self, item_id: str) -> ItemRead | None:
        """Retrieve an item by ID if present.

        Args:
            item_id: Unique identifier string.

        Returns:
            Stored `ItemRead` or `None`.
        """
        with self._lock:
            return self._items.get(item_id)

    def add(self, payload: ItemCreate) -> ItemRead:
        """Create and store a new item record.

        Args:
            payload: Validated `ItemCreate` payload.

        Returns:
            Stored `ItemRead` with a generated UUID and UTC timestamp.
        """
        record = ItemRead(
            id=uuid4().hex[:12],
            name=payload.name,
            summary=payload.summary,
            created_at=datetime.now(UTC),
        )
        with self._lock:
            self._items[record.id] = record
        return record

    def delete(self, item_id: str) -> bool:
        """Remove an item by ID if it exists.

        Args:
            item_id: Unique identifier string.

        Returns:
            `True` when deleted, `False` when absent.
        """
        with self._lock:
            return self._items.pop(item_id, None) is not None
