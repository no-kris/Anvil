"""Repository factory selecting SQLAlchemy (Postgres) or in-memory storage."""

from __future__ import annotations

from sqlalchemy import Engine

from app.core.config import Settings
from app.db.session import Base, create_db_engine, create_session_factory
from app.repositories.in_memory_item_repo import InMemoryItemRepository
from app.repositories.sqlalchemy_item_repo import SqlAlchemyItemRepository
from app.schemas.item import ItemCreate
from app.services.protocols import ItemRepository


def create_item_repository(settings: Settings) -> tuple[ItemRepository, Engine | None]:
    """Build the configured `ItemRepository` and optional SQLAlchemy `Engine`.

    When `settings.database_url` is set, initializes a Postgres/SQLAlchemy
    repository and ensures tables exist; otherwise falls back to the starter
    `InMemoryItemRepository` for zero-setup local runs.

    Args:
        settings: Application configuration singleton.

    Returns:
        Tuple of `(repository, engine)` so app lifespan can dispose `engine`.
    """
    if settings.database_url is not None:
        engine = create_db_engine(
            settings.database_url.get_secret_value(),
            echo=settings.database_echo,
        )
        Base.metadata.create_all(bind=engine)
        session_factory = create_session_factory(engine)
        return SqlAlchemyItemRepository(session_factory), engine

    repo = InMemoryItemRepository(
        seed_items=[
            ItemCreate(
                name="Sample Item",
                summary="Seeded starter record demonstrating FastAPI -> TypeScript sync.",
            )
        ]
    )
    return repo, None
