"""SQLAlchemy 2.0 engine and session factory helpers (Postgres-first)."""

from __future__ import annotations

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    """Shared declarative base class for all SQLAlchemy ORM models."""


def create_db_engine(database_url: str, *, echo: bool = False) -> Engine:
    """Create a configured SQLAlchemy `Engine` for Postgres or SQLite tests.

    Applies `pool_pre_ping=True` for resilient Postgres connections and uses
    `StaticPool` when targeting an in-memory SQLite database in unit tests.

    Args:
        database_url: SQLAlchemy connection URL (e.g. `postgresql+psycopg://...`).
        echo: When True, emit SQL statements via SQLAlchemy logging.

    Returns:
        Configured SQLAlchemy `Engine` instance.
    """
    if database_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
        if ":memory:" in database_url:
            return create_engine(
                database_url,
                echo=echo,
                connect_args=connect_args,
                poolclass=StaticPool,
            )
        return create_engine(database_url, echo=echo, connect_args=connect_args)

    return create_engine(
        database_url,
        echo=echo,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a reusable `sessionmaker` bound to the given engine.

    Args:
        engine: Active SQLAlchemy `Engine`.

    Returns:
        Configured `sessionmaker[Session]` with `expire_on_commit=False`.
    """
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
