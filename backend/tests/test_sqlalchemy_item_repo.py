"""Behavioral tests verifying `SqlAlchemyItemRepository` and factory wiring."""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import inspect

from app.core.config import Settings, get_settings
from app.db.session import Base, create_db_engine, create_session_factory
from app.main import create_app
from app.repositories.sqlalchemy_item_repo import SqlAlchemyItemRepository
from app.schemas.item import ItemCreate


def test_sqlalchemy_repository_crud_lifecycle() -> None:
    engine = create_db_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    repo = SqlAlchemyItemRepository(create_session_factory(engine))

    try:
        created = repo.add(ItemCreate(name="Postgres Ready", summary="ORM row"))
        assert repo.get_by_id(created.id) == created
        assert [item.id for item in repo.list_all()] == [created.id]

        assert repo.delete(created.id) is True
        assert repo.delete(created.id) is False
        assert repo.get_by_id(created.id) is None
    finally:
        engine.dispose()


def test_app_factory_wires_sqlalchemy_when_database_url_configured() -> None:
    settings = Settings(
        app_env="test",
        app_api_key=SecretStr("DUMMY_TEST_API_KEY"),
        database_url=SecretStr("sqlite:///:memory:"),
    )
    app = create_app(settings=settings)
    app.dependency_overrides[get_settings] = lambda: settings

    with TestClient(app) as client:
        created = client.post(
            "/api/v1/items",
            json={"name": "Persisted", "summary": "Via SQLAlchemy"},
            headers={"X-API-Key": "DUMMY_TEST_API_KEY"},
        )
        assert created.status_code == 201
        assert client.get("/api/v1/items").json()["total"] == 1


def test_alembic_initial_migration_upgrades_and_downgrades(tmp_path: Path) -> None:
    db_file = tmp_path / "alembic_test.db"
    db_url = f"sqlite:///{db_file.as_posix()}"
    backend_dir = Path(__file__).resolve().parents[1]

    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", db_url)

    command.upgrade(alembic_cfg, "head")
    engine = create_db_engine(db_url)
    try:
        assert "items" in inspect(engine).get_table_names()
    finally:
        engine.dispose()

    command.downgrade(alembic_cfg, "base")
    engine = create_db_engine(db_url)
    try:
        assert "items" not in inspect(engine).get_table_names()
    finally:
        engine.dispose()
