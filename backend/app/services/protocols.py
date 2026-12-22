"""Service-layer Protocol interfaces enforcing Dependency Inversion."""

from __future__ import annotations

from typing import Protocol

from app.schemas.item import ItemCreate, ItemRead


class ItemRepository(Protocol):
    """Persistence contract for storing and retrieving items.

    Implementations (in-memory, SQL, etc.) satisfy this interface structurally
    without tight coupling to the service layer.
    """

    def list_all(self) -> list[ItemRead]:
        """Return all stored items ordered consistently.

        Returns:
            List of stored `ItemRead` records.
        """
        ...

    def get_by_id(self, item_id: str) -> ItemRead | None:
        """Look up a single item by its unique identifier.

        Args:
            item_id: Unique item identifier string.

        Returns:
            Matching `ItemRead` if found, otherwise `None`.
        """
        ...

    def add(self, payload: ItemCreate) -> ItemRead:
        """Persist a new item and return its stored representation.

        Args:
            payload: Validated creation schema.

        Returns:
            Newly created `ItemRead` with generated ID and timestamp.
        """
        ...

    def delete(self, item_id: str) -> bool:
        """Remove an item by identifier.

        Args:
            item_id: Unique identifier of the item to remove.

        Returns:
            `True` if an item was removed, `False` if it did not exist.
        """
        ...
