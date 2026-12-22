"""Health check API route."""

from __future__ import annotations

from fastapi import APIRouter

from app.core.dependencies import SettingsDep
from app.schemas.item import HealthResponse

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthResponse, operation_id="getHealth")
def get_health(settings: SettingsDep) -> HealthResponse:
    """Report basic service health and active runtime environment.

    Args:
        settings: Injected application configuration singleton.

    Returns:
        `HealthResponse` confirming the API is reachable.
    """
    return HealthResponse(status="ok", environment=settings.app_env)
