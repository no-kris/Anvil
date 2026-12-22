"""Application configuration singleton backed by environment variables."""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

type PositiveFloat = Annotated[float, Field(gt=0)]
type NonNegativeInt = Annotated[int, Field(ge=0)]


class Settings(BaseSettings):
    """Typed runtime configuration loaded once from environment variables or `.env`.

    Use `get_settings()` (singleton) or the `SettingsDep` FastAPI dependency
    instead of instantiating this class repeatedly.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Agentic Template API"
    app_env: str = "development"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    # Optional SQLAlchemy URL (Postgres in prod/Docker; unset uses in-memory starter repo).
    database_url: SecretStr | None = None
    database_echo: bool = False

    # Dummy defaults ensure safe local/test startup without leaking real keys.
    app_api_key: SecretStr = SecretStr("DUMMY_APP_API_KEY_REPLACE_ME")
    external_api_base_url: str = "https://api.example.invalid"
    external_api_key: SecretStr = SecretStr("DUMMY_EXTERNAL_API_KEY_REPLACE_ME")

    external_timeout_seconds: PositiveFloat = 5.0
    external_max_concurrency: Annotated[int, Field(ge=1, le=50)] = 4
    external_rate_limit_per_sec: PositiveFloat = 2.0
    external_cache_ttl_seconds: PositiveFloat = 60.0
    external_max_retries: Annotated[int, Field(ge=0, le=3)] = 2


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached singleton `Settings` instance.

    Use this directly or via `SettingsDep`. In tests, call
    `get_settings.cache_clear()` if overriding environment variables.

    Returns:
        The singleton `Settings` configuration object.
    """
    return Settings()
