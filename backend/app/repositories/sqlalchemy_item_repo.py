"""Flexible SQLAlchemy repository implementing `ItemRepository` (Postgres-ready)."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import ItemRecord
from app.schemas.item import ItemCreate, ItemRead


class SqlAlchemyItemRepository:
    """SQLAlchemy-backed implementation of the `ItemRepository` protocol.

    Accepts a `sessionmaker` via composition so Postgres runs in production
    while lightweight SQLite engines can verify SQL behavior in unit tests.
    """

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        """Initialize the repository with a SQLAlchemy session factory.

        Args:
            session_factory: Callable producing scoped `Session` instances.
        """
        self._session_factory = session_factory

    @staticmethod
    def _to_schema(record: ItemRecord) -> ItemRead:
        """Convert an ORM `ItemRecord` row into a Pydantic `ItemRead` DTO.

        Args:
            record: Persisted SQLAlchemy model instance.

        Returns:
            Serialized `ItemRead` schema with UTC-aware timestamp.
        """
        created_at = record.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=UTC)
        return ItemRead(
            id=record.id,
            name=record.name,
            summary=record.summary,
            created_at=created_at,
        )

    def list_all(self) -> list[ItemRead]:
        """Query all persisted items ordered by creation timestamp.

        Returns:
            Ordered list of `ItemRead` records.
        """
        stmt = select(ItemRecord).order_by(ItemRecord.created_at.asc())
        with self._session_factory() as session:
            rows = session.scalars(stmt).all()
        return [self._to_schema(row) for row in rows]

    def get_by_id(self, item_id: str) -> ItemRead | None:
        """Fetch a single item row by primary key.

        Args:
            item_id: Unique item identifier.

        Returns:
            Matching `ItemRead` if found, otherwise `None`.
        """
        with self._session_factory() as session:
            row = session.get(ItemRecord, item_id)
        return self._to_schema(row) if row is not None else None

    def add(self, payload: ItemCreate) -> ItemRead:
        """Insert a new item row inside a transaction and return its DTO.

        Args:
            payload: Validated `ItemCreate` payload.

        Returns:
            Persisted `ItemRead` record.
        """
        record = ItemRecord(
            id=uuid4().hex[:12],
            name=payload.name,
            summary=payload.summary,
            created_at=datetime.now(UTC),
        )
        with self._session_factory() as session:
            session.add(record)
            session.commit()
            session.refresh(record)
        return self._to_schema(record)

    def delete(self, item_id: str) -> bool:
        """Delete an item row by primary key if it exists.

        Args:
            item_id: Unique item identifier.

        Returns:
            `True` if a row was deleted, `False` if absent.
        """
        with self._session_factory() as session:
            row = session.get(ItemRecord, item_id)
            if row is None:
                return False
            session.delete(row)
            session.commit()
            return True
