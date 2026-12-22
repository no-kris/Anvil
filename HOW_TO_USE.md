# How to Use This Agentic Engineering Template

A practical, step-by-step guide for starting new projects, dropping the agent
harness into existing repos, developing with Flexible TDD, running in the
Tinyproxy Docker sandbox, and keeping AI usage costs low.

---

## 1. Two Ways to Use This Template

### A. Start a Brand-New Full-Stack Project
Clone this repository (or use `scripts/install_kit.py --mode full`) and run the
initial setup once:

```bash
# 1. Enable the cross-CLI Git pre-commit guard (blocks .env leaks & runs fast lint)
git config core.hooksPath .githooks

# 2. Backend setup (Python 3.12 + uv)
cd backend
cp .env.example .env
uv sync

# 3. Frontend setup (Node 22 + npm)
cd ../frontend
cp .env.example .env
npm install

# 4. Sync FastAPI schemas -> TypeScript types & run all checks
cd ..
python scripts/sync_types.py
python scripts/check.py
```

Run locally in two terminals (in-memory repo works immediately without Postgres):
```bash
# Terminal 1: FastAPI API on http://127.0.0.1:8000
cd backend && uv run uvicorn app.main:app --reload

# Terminal 2: React + Vite dev server on http://localhost:5173 (proxies /api)
cd frontend && npm run dev
```

### B. Drop the Agent Kit Into Any Existing Project
Use the included installer from this template repo. By default it **never
overwrites** existing files (add `--dry-run` to preview or `--force` to
overwrite):

```bash
# Rules, multi-tool shims, skills, Antigravity hooks, .memory/, pre-commit, scripts
python scripts/install_kit.py /path/to/your-project --mode harness

# Same as above + Tinyproxy allowlist & hardened Docker agent sandbox
python scripts/install_kit.py /path/to/your-project --mode docker

# Complete starter (harness + Docker sandbox + FastAPI + React/TS + GitHub Actions CI)
python scripts/install_kit.py /path/to/new-project --mode full
```

Then inside the target project, enable the Git pre-commit guard:
```bash
git config core.hooksPath .githooks
```

---

## 2. Running Safely in the Docker + Tinyproxy Sandbox

To prevent any coding agent from reaching arbitrary internet hosts, run the CLI
inside `agent-sandbox` (non-root user, attached **only** to Docker's
`internal: true` network behind Tinyproxy's default-deny allowlist):

```bash
# Start Postgres, FastAPI backend (:8000), React frontend (:8080), and Tinyproxy
docker compose up -d --build

# Build and launch Antigravity CLI (`agy`) inside the sandbox
docker compose --profile agent build agent-sandbox
docker compose --profile agent run --rm agent-sandbox agy
```

### Switching Agentic CLIs
All rules live in `AGENTS.md` with thin shims for Claude Code (`CLAUDE.md`),
Cursor (`.cursor/rules/project.mdc`), and Copilot (`.github/copilot-instructions.md`).
To swap the CLI installed inside `agent-sandbox`:

```bash
# Options: antigravity (default), claude, codex, all, none
AGENT_CLI=claude docker compose --profile agent build agent-sandbox
docker compose --profile agent run --rm -e ANTHROPIC_API_KEY agent-sandbox claude
```

### Tightening Network Access
Edit `docker/tinyproxy/allowlist.txt` using `(^|\.)domain\.tld$` patterns:
- Comment out AI providers you aren't actively using.
- Comment out PyPI / npm registries once dependencies are installed for near-offline runs.
- See [docs/docker-sandbox.md](./docs/docker-sandbox.md) for proxy verification tests.

---

## 3. Day-to-Day Flexible TDD Workflow

1. **Before architectural changes**, let the agent check `.memory/INDEX.md` so settled
   decisions aren't re-litigated.
2. **Backend feature flow** (`backend/`):
   - Write 2–5 focused behavioral tests first in `backend/tests/` (mocking any
     external HTTP calls with `httpx.MockTransport`).
   - Run only the target test file while iterating:
     `uv run pytest tests/test_<feature>.py`
   - Define Pydantic v2 schemas in `app/schemas/`, `Protocol` interfaces in
     `app/services/protocols.py`, business logic in `app/services/`, and thin
     routes with explicit `operation_id` in `app/api/routes/`.
   - Include concise Google-style docstrings on all functions/methods (Ruff `D`
     enforces this automatically).
   - Regenerate frontend TypeScript types immediately after schema/route edits:
     `python scripts/sync_types.py`
3. **Frontend feature flow** (`frontend/`):
   - Import generated types via `src/types/api.ts` (never hand-write backend DTOs).
   - Use `useState` for simple UI state and `useReducer` + custom hooks for
     async/multi-step workflows (no Redux).
   - Always wire `AbortController` cleanup in `useEffect` and guard buttons with
     `state.submitting` to prevent API spamming.
   - Run targeted tests while iterating:
     `npx vitest run src/features/<feature>/<file>.test.ts`
4. **Before committing**, run the unified zero-token quality gate once:
   ```bash
   python scripts/check.py
   ```

---

## 4. Using Postgres & Alembic Migrations

When `DATABASE_URL` is unset in `backend/.env`, FastAPI uses `InMemoryItemRepository`
so unit tests and quick experiments need zero DB setup. When `DATABASE_URL` is set
(as in `docker-compose.yml`), `create_item_repository()` automatically switches to
`SqlAlchemyItemRepository` on Postgres.

```bash
# Apply migrations to Postgres (reads DATABASE_URL from backend/.env)
cd backend
uv run alembic upgrade head

# Create a new migration after editing app/db/models.py
uv run alembic revision --autogenerate -m "add_tags_column"

# Roll back one revision
uv run alembic downgrade -1
```

---

## 5. Secrets & External API Hygiene

- Put **only** `DUMMY_*` placeholders in `.env.example` and tests—never real keys.
- Load all secrets into Pydantic `SecretStr` fields in `backend/app/core/config.py`.
- Route outbound HTTP calls through `SafeExternalClient` (`app/core/http_client.py`),
  which enforces timeouts, concurrency limits, token-bucket rate limiting, TTL
  caching for idempotent GETs, and capped exponential backoff.
- Two deterministic safety nets prevent accidental secret leaks at zero token cost:
  - Antigravity `PreToolUse` hook (`.agents/hooks.json`) blocks writing `.env` or
    real-looking keys before the edit happens.
  - Git `.githooks/pre-commit` + GitHub Actions `gitleaks` catch anything across
    all CLIs and manual commits.

---

## 6. Recording Decisions in `.memory/`

When you make a durable architectural choice (not a daily log):
1. Copy `.memory/decisions/0000-template.md` to `0004-your-decision.md` (`<= 80` lines).
2. Document **why** the choice was made and its trade-offs.
3. Add a one-line row to `.memory/INDEX.md`.
4. If replacing an older decision, mark the old ADR `Superseded by ADR-XXXX`.

---

## 7. Keeping AI Usage Costs Low

- **One primary agent per focused task/PR**—avoid multi-agent swarms on routine work.
- **Start fresh sessions** (or run `/compact`) after finishing each feature or PR.
- **Let deterministic tools find lint/type/docstring bugs** (`python scripts/check.py`)
  rather than asking the model to manually review formatting or types.
- **Keep files small**: `scripts/check.py` enforces `<= 250` lines per source file,
  `<= 200` lines per test file, and `<= 80` lines per `.memory/` doc so agents
  read less context and write cleaner code.
