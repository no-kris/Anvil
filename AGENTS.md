# Agent Engineering Guide

Stack: **Python / FastAPI** (`backend/`) + **React / TypeScript** (`frontend/`).
Goal: secure, readable, reliable software with **minimal token usage**.

## 1. Cost & Context Discipline (Always Follow)

- **Progressive disclosure**: Read only the files and skills needed for the current task. Check `.agents/skills/` before multi-step work.
- **Scoped rules**: Read `backend/AGENTS.md` only for backend work and `frontend/AGENTS.md` only for frontend work.
- **Search before reading**: Use targeted searches (`rg` / grep) and line ranges instead of reading entire files or directories.
- **Batch tool calls**: Combine independent reads, edits, and shell checks in one turn.
- **Quiet, targeted feedback**: Run single test files with concise flags (`pytest path/test_x.py -q --tb=short`, `npx vitest run path/x.test.ts`) while iterating; run full checks once before finishing.
- **Deterministic tools first**: Let `ruff`, `ty`, `oxlint`, `tsc`, and `scripts/sync_types.py` catch formatting, docstring, lint, and type issues—never spend extra turns manually auditing what linters check.
- **No unnecessary subagents**: Handle straightforward tasks directly. If delegating mechanical searches, prefer fast/light models.

## 2. Flexible TDD Workflow

Use the `flexible-tdd` skill for non-trivial changes. Match rigor to risk:
- **Test-First (Red -> Green -> Refactor)**: Business logic, API contracts, auth/security guards, rate limiting, reducers/state machines, bug fixes.
- **Test-After**: UI wiring, exploratory prototypes (add behavioral tests once design settles).
- **Skip Tests**: Trivial styling, copy edits, or pure static config.

### Anti-Bloat Rules
- Keep production modules **<= 250 lines** and test files **<= 200 lines** (split cleanly if growing larger).
- Test **observable behavior, contracts, and security boundaries**—never private helpers, trivial getters, or framework internals.
- Prefer `pytest.mark.parametrize` / `it.each` over repetitive test boilerplate.

## 3. Architecture & Security Invariants

- **Clean OOP & boundaries**: Favor composition over inheritance, narrow interfaces (`Protocol` in Python, interfaces/types in TS), and clear layer separation (transport -> service -> repository/client).
- **Single source of truth for types**: Backend Pydantic schemas own API contracts. Never duplicate backend types by hand in `frontend/`; run `python scripts/sync_types.py` after any schema/endpoint change.
- **Secrets & external APIs**:
  - Never commit real secrets or API keys. Use `DUMMY_*` placeholders in `.env.example` and tests.
  - Never hit live external APIs in tests—mock or stub all external HTTP calls.
  - Protect outbound HTTP calls with timeouts, concurrency/rate limits, caching where idempotent, and bounded retries with backoff.
- **Vocabulary & ADRs**: Check `.memory/INDEX.md` before architectural changes; align naming with `docs/glossary.md` when in doubt.

## 4. Quick Commands

```bash
# Sync FastAPI OpenAPI -> frontend/src/types/api.generated.ts
python scripts/sync_types.py

# Unified quality gate (budgets, secrets, backend, types, frontend)
python scripts/check.py

# Backend (from backend/)
uv run ruff check . && uv run ty check && uv run pytest -q --tb=short

# Frontend (from frontend/)
npm run lint && npm run typecheck && npm run test
```

## 5. On-Demand Skills (`.agents/skills/`)

- `flexible-tdd`: Risk-based Red/Green/Refactor workflow and lean test design.
- `backend-fastapi`: Schemas, singletons, function factories, `Annotated` types, docstrings, and safe external HTTP clients.
- `frontend-react-ts`: React hooks, `useReducer` state machines (no Redux), strict TS, and generated API types.
- `sync-api-types`: Regenerating TypeScript types from FastAPI OpenAPI.
- `cost-control`: Low-token engineering tactics for long or complex sessions.
- `security-review`: Pre-PR security, secret hygiene, and API rate-limit audit.
