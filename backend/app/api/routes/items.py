"""Thin FastAPI router for item CRUD endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Response, status

from app.core.dependencies import ApiKeyGuardDep, ItemServiceDep, WriteRateLimitDep
from app.schemas.item import ItemCreate, ItemListResponse, ItemRead
from app.services.item_service import ItemNotFoundError

router = APIRouter(prefix="/items", tags=["items"])

type ItemIdPath = Annotated[str, Path(min_length=1, max_length=64, description="Unique item ID")]


@router.get("", response_model=ItemListResponse, operation_id="listItems")
def list_items(service: ItemServiceDep) -> ItemListResponse:
    """List all items currently stored in the application.

    Args:
        service: Injected `ItemService` instance.

    Returns:
        `ItemListResponse` containing items and total count.
    """
    return service.list_items()


@router.post(
    "",
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED,
    operation_id="createItem",
)
def create_item(
    payload: ItemCreate,
    service: ItemServiceDep,
    _auth: ApiKeyGuardDep,
    _rate_limit: WriteRateLimitDep,
) -> ItemRead:
    """Create a new item after validating API key, rate limit, and schema.

    Args:
        payload: Validated `ItemCreate` JSON body.
        service: Injected `ItemService` instance.
        _auth: API key guard dependency protecting write access.
        _rate_limit: Sliding-window rate limit dependency preventing spam.

    Returns:
        The newly created `ItemRead` record.

    Raises:
        HTTPException: 422 Unprocessable Entity if normalized name is blank.
    """
    try:
        return service.create_item(payload)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="deleteItem",
)
def delete_item(
    item_id: ItemIdPath,
    service: ItemServiceDep,
    _auth: ApiKeyGuardDep,
    _rate_limit: WriteRateLimitDep,
) -> Response:
    """Delete an existing item by ID.

    Args:
        item_id: Path parameter identifying the item to remove.
        service: Injected `ItemService` instance.
        _auth: API key guard dependency protecting write access.
        _rate_limit: Sliding-window rate limit dependency preventing spam.

    Returns:
        Empty HTTP 204 response when deletion succeeds.

    Raises:
        HTTPException: 404 Not Found when the item does not exist.
    """
    try:
        service.delete_item(item_id)
    except ItemNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
