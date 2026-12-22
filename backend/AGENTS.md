# Backend Rules (`backend/` — Python + FastAPI)

Read root `AGENTS.md` first. Load `.agents/skills/backend-fastapi/SKILL.md` when adding new endpoints, services, or external API integrations.

## 1. FastAPI & Python Patterns

- **Schemas (Pydantic v2)**: Separate request (`*Create`/`*Update`), response (`*Read`/`*ListResponse`), and internal config models. Set `model_config = ConfigDict(extra="forbid")` on request schemas.
- **`Annotated` types everywhere**: Define reusable type aliases (`type SettingsDep = Annotated[Settings, Depends(get_settings)]`, constrained strings `Annotated[str, Field(min_length=1, max_length=120)]`) instead of repeating raw `Depends(...)` or `Field(...)` inline.
- **Singletons**:
  - Configuration via `pydantic_settings.BaseSettings` cached with `@lru_cache(maxsize=1)`.
  - Shared I/O clients (`httpx.AsyncClient`, DB pools) initialized once in FastAPI `lifespan` and closed cleanly on shutdown.
- **Function factories**:
  - Use `create_app()` for app construction (enables clean isolated testing).
  - Use factories for parameterized dependencies (`make_api_key_guard(...)`, `make_rate_limiter(...)`) and service wiring.
- **OOP & Layering**:
  - `api/routes/` (thin HTTP parsing/responses, explicit `operation_id`) -> `services/` (business rules) -> `repositories/` & `core/http_client.py` (data/external I/O).
  - Define boundaries with `typing.Protocol`; inject concrete implementations via FastAPI dependencies (Dependency Inversion).

## 2. Mandatory Docstrings (Enforced by Ruff `D`)

Every function, method, and class must include a concise **Google-style docstring** covering:
1. **What it does** (one clear summary line).
2. **How it's used** (`Args:` for parameters; short usage note if factory/dependency).
3. **What it returns** (`Returns:` and `Raises:` when raising domain/HTTP exceptions).

Keep docstrings crisp—no multi-paragraph essays.

## 3. Secrets & Safe External API Calls

- Store credentials in `SecretStr` fields; never log or serialize `.get_secret_value()`.
- Put placeholder dummy values (`DUMMY_<SERVICE>_API_KEY`) in `.env.example` and test fixtures.
- Never spam external APIs:
  - Always set explicit `httpx.Timeout`.
  - Enforce concurrency limits (`asyncio.Semaphore`) and rate limits (token bucket / sliding window).
  - Cache idempotent `GET` responses with a bounded TTL where appropriate.
  - Cap retries (e.g., `max_retries <= 3`) with exponential backoff + jitter, retrying **only** transient network errors, `429`, or `5xx`.
- Tests must **never** perform real network calls—use `httpx.MockTransport` or in-memory stubs.

## 4. Verification & Hygiene

- Keep modules **<= 250 lines** and test files **<= 200 lines**.
- After modifying Pydantic schemas or routes, run `python ../scripts/sync_types.py`.
- Run: `uv run ruff check . && uv run ty check && uv run pytest -q --tb=short`.
