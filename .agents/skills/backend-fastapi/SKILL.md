---
name: backend-fastapi
description: >-
  Runbook for building Python/FastAPI endpoints, schemas, singletons, function
  factories, Annotated dependencies, Google docstrings, and rate-limited
  external API clients. Use for backend feature work or refactoring.
---

# Python / FastAPI Engineering Runbook

Follow this layered architecture when adding or modifying backend features:

```text
api/routes/ (HTTP contract, thin)
    -> services/ (business rules, Protocol interfaces)
        -> repositories/ (persistence) | core/http_client.py (external APIs)
```

## 1. Schemas & `Annotated` Types (`app/schemas/`)

- Use Pydantic v2 `BaseModel`.
- Separate `*Create` / `*Update` (`extra="forbid"`) from `*Read` responses.
- Define reusable constrained aliases with `Annotated`:
  ```python
  type NonEmptyName = Annotated[str, Field(min_length=1, max_length=120)]
  ```
- Export clean OpenAPI types: give every route an explicit `operation_id` and
  `response_model`.

## 2. Singletons & Function Factories (`app/core/`)

- **Settings singleton**: `BaseSettings` with `SecretStr` credentials, cached via
  `@lru_cache(maxsize=1)`.
- **Lifespan singletons**: Construct shared `httpx.AsyncClient` or DB pools in
  `create_app()`'s `lifespan` context manager and close them on shutdown.
- **Function factories**: Parameterize reusable dependencies with factories
  (e.g., `make_api_key_guard(header_name=...)`, `make_rate_limiter(...)`) so
  routes compose cleanly via `Annotated[None, Depends(...)]`.

## 3. OOP & Dependency Inversion (`app/services/`)

- Define storage/client contracts with `typing.Protocol` in `services/protocols.py`.
- Inject dependencies into service `__init__` (composition over inheritance).
- Avoid deep class hierarchies; prefer small classes with one clear responsibility.

## 4. Mandatory Google-Style Docstrings

Every function, method, and class needs a concise docstring stating **what it
does**, **how it's used** (`Args:`), and **what it returns** (`Returns:`):

```python
def create_item(self, payload: ItemCreate) -> ItemRead:
    """Create and persist a new item after normalizing its name.

    Args:
        payload: Validated item creation payload from the API layer.

    Returns:
        The persisted item representation including its generated ID.
    """
```

## 5. Safe External API Calls (No Spamming)

- Store keys in `SecretStr`; add `DUMMY_<NAME>_API_KEY` to `backend/.env.example`.
- Route outbound requests through `SafeExternalClient` (`app/core/http_client.py`)
  which enforces timeouts, concurrency semaphore, rate limiting, TTL caching,
  and capped exponential backoff retries.
- Mock all outbound calls in tests with `httpx.MockTransport`.

## 6. Verification

1. Run targeted tests: `uv run pytest tests/test_<feature>.py -q --tb=short`
2. If any schema or route changed, sync TS types: `python scripts/sync_types.py`
3. Run backend checks: `uv run ruff check . && uv run ty check && uv run pytest -q --tb=short`
