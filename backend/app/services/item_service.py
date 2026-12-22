"""Domain service encapsulating item business rules via composition."""

from __future__ import annotations

from app.schemas.item import ItemCreate, ItemListResponse, ItemRead
from app.services.protocols import ItemRepository


class ItemNotFoundError(LookupError):
    """Raised when an operation references an item ID that does not exist."""


class ItemService:
    """Coordinate item workflows without depending on a specific storage engine."""

    def __init__(self, repository: ItemRepository) -> None:
        """Initialize the service with an injected repository contract.

        Args:
            repository: Concrete `ItemRepository` implementation.
        """
        self._repository = repository

    def list_items(self) -> ItemListResponse:
        """Retrieve all items wrapped in a typed collection response.

        Returns:
            `ItemListResponse` containing the item list and total count.
        """
        items = self._repository.list_all()
        return ItemListResponse(items=items, total=len(items))

    def create_item(self, payload: ItemCreate) -> ItemRead:
        """Normalize input fields and persist a new item.

        Args:
            payload: Validated `ItemCreate` payload from the transport layer.

        Returns:
            The persisted `ItemRead` record.

        Raises:
            ValueError: If the normalized item name is empty.
        """
        cleaned_name = payload.name.strip()
        if not cleaned_name:
            raise ValueError("Item name cannot be blank.")
        normalized = ItemCreate(name=cleaned_name, summary=payload.summary.strip())
        return self._repository.add(normalized)

    def delete_item(self, item_id: str) -> None:
        """Delete an item or raise `ItemNotFoundError` if missing.

        Args:
            item_id: Unique identifier of the item to delete.

        Raises:
            ItemNotFoundError: When no item matches `item_id`.
        """
        if not self._repository.delete(item_id):
            raise ItemNotFoundError(f"Item '{item_id}' not found.")
