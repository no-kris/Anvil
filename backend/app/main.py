"""FastAPI application factory with lifespan-managed singletons."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.health import router as health_router
from app.api.routes.items import router as items_router
from app.core.config import Settings, get_settings
from app.core.http_client import create_external_http_client
from app.core.middleware import register_request_logging_middleware
from app.repositories.factory import create_item_repository
from app.services.protocols import ItemRepository


def create_app(
    *,
    settings: Settings | None = None,
    item_repository: ItemRepository | None = None,
) -> FastAPI:
    """Construct and configure a FastAPI application instance.

    Using an application factory keeps production startup and isolated test
    instances completely clean without global mutable state leaks.

    Args:
        settings: Optional settings override (defaults to singleton `get_settings()`).
        item_repository: Optional repository override for tests or custom adapters.

    Returns:
        Configured `FastAPI` application ready for ASGI execution.
    """
    active_settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app_instance: FastAPI) -> AsyncGenerator[None]:
        """Manage shared singleton resources across app startup and shutdown.

        Args:
            app_instance: Running FastAPI application receiving `app.state` bindings.

        Returns:
            Async generator yielding control while the server handles requests.
        """
        raw_http_client, safe_http_client = create_external_http_client(active_settings)
        if item_repository is not None:
            active_repo, db_engine = item_repository, None
        else:
            active_repo, db_engine = create_item_repository(active_settings)

        app_instance.state.item_repository = active_repo
        app_instance.state.external_client = safe_http_client
        try:
            yield
        finally:
            await raw_http_client.aclose()
            if db_engine is not None:
                db_engine.dispose()

    app = FastAPI(
        title=active_settings.app_name,
        version="0.1.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "X-API-Key", "X-Request-ID"],
    )
    register_request_logging_middleware(app)

    app.include_router(health_router, prefix="/api/v1")
    app.include_router(items_router, prefix="/api/v1")
    return app


app = create_app()
