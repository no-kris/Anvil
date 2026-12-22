"""Alembic migration environment wired to `Settings.database_url`."""

from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

import app.db.models  # noqa: F401 - register ORM models on Base.metadata
from app.core.config import get_settings
from app.db.session import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _resolve_database_url() -> str:
    """Resolve the SQLAlchemy URL from Alembic config or `Settings.database_url`.

    Returns:
        Database URL string for migration execution.

    Raises:
        RuntimeError: When neither `sqlalchemy.url` nor `DATABASE_URL` is configured.
    """
    configured = config.get_main_option("sqlalchemy.url")
    if configured:
        return configured
    settings = get_settings()
    if settings.database_url is None:
        raise RuntimeError(
            "DATABASE_URL is not set. Configure DATABASE_URL before running Alembic migrations."
        )
    return settings.database_url.get_secret_value()


def run_migrations_offline() -> None:
    """Run migrations in offline SQL-script mode without a live DB connection.

    Returns:
        None.
    """
    context.configure(
        url=_resolve_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations against a live database connection inside a transaction.

    Returns:
        None.
    """
    section = config.get_section(config.config_ini_section) or {}
    section["sqlalchemy.url"] = _resolve_database_url()
    connectable = engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
