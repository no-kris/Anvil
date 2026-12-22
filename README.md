# Agentic Engineering Template (FastAPI + React/TypeScript)

> **New here?** Read the step-by-step **[How to Use Guide](./HOW_TO_USE.md)** for full setup, drop-in installation, Flexible TDD workflows, Postgres migrations, and Docker sandbox usage.

A portable, low-token-cost agentic engineering template combining:
- **Multi-tool agent harness** (Antigravity-native `.agents/` + canonical `AGENTS.md`, plus thin shims for Claude Code, Cursor, and GitHub Copilot)
- **Flexible TDD workflow** with hard anti-bloat file budgets (`<= 250` source lines, `<= 200` test lines)
- **Python / FastAPI backend** using Pydantic v2 schemas, `Annotated` types, singletons, function factories, `Protocol` OOP boundaries, flexible SQLAlchemy/Postgres repository, mandatory Google docstrings, dummy API keys, and a rate-limited/cached external HTTP client
- **React / TypeScript frontend** using strict TypeScript, `useReducer` state machines (no Redux), `AbortController` fetch hygiene, and **zero hand-duplicated backend types** via `openapi-typescript`
- **CI/Security & Isolated Docker Sandbox**: GitHub Actions build + security workflow (`.github/workflows/ci.yml`), Postgres + FastAPI + React `docker-compose.yml`, and a Tinyproxy default-deny egress allowlist sandbox (`docs/docker-sandbox.md`)
- **Ultra-fast Rust tooling** (`uv`, `ruff`, `ty`, `oxlint`, `vitest`) to offload deterministic checks away from LLM tokens

---

## Repository Layout

```text
├── HOW_TO_USE.md                    # Step-by-step guide for daily use & drop-in setup
├── AGENTS.md                        # Lean root rules (~90 lines; low always-on token cost)
├── CLAUDE.md                        # Thin pointer -> AGENTS.md
├── .cursor/rules/project.mdc        # Thin pointer -> AGENTS.md
├── .github/
│   ├── copilot-instructions.md      # Thin pointer -> AGENTS.md
│   └── workflows/ci.yml             # Build, contract sync, secret & CVE checks
├── .agents/
│   ├── hooks.json                   # Zero-token PreToolUse secret & .env guard
│   ├── scripts/pre_tool_guard.py    # Deterministic hook implementation
│   └── skills/                      # On-demand runbooks (progressive disclosure)
│       ├── flexible-tdd/SKILL.md
│       ├── backend-fastapi/SKILL.md
│       ├── frontend-react-ts/SKILL.md
│       ├── sync-api-types/SKILL.md
│       ├── cost-control/SKILL.md
│       └── security-review/SKILL.md
├── docker/
│   ├── tinyproxy/                   # Default-deny egress allowlist proxy
│   ├── agent/Dockerfile             # Hardened non-root agent sandbox
│   ├── backend/Dockerfile
│   └── frontend/Dockerfile
├── docker-compose.yml               # Postgres + app + internal-net Tinyproxy sandbox
├── docs/
│   ├── glossary.md                  # Shared technical coding glossary (on-demand)
│   └── docker-sandbox.md            # Proxy-isolated agent container runbook
├── .memory/                         # On-demand ADRs & domain references (<= 80 lines/file)
│   ├── INDEX.md
│   ├── decisions/
│   └── references/
├── .githooks/pre-commit             # Fast cross-CLI Git secret & lint guard
├── scripts/
│   ├── install_kit.py               # One-command drop-in installer into any repo
│   ├── export_openapi.py            # Offline FastAPI OpenAPI JSON exporter
│   ├── sync_types.py                # FastAPI OpenAPI -> frontend api.generated.ts
│   └── check.py                     # Unified quality gate (`--fast` for pre-commit)
├── backend/
│   ├── AGENTS.md                    # Scoped FastAPI rules (only loaded in backend/)
│   ├── .env.example                 # Dummy placeholder keys + safe HTTP limits
│   ├── pyproject.toml               # uv + Ruff (with Google docstrings `D`) + ty + pytest
│   ├── app/                         # Layered FastAPI starter
│   └── tests/                       # Lean behavioral tests (mocked HTTP, zero live API calls)
└── frontend/
    ├── AGENTS.md                    # Scoped React/TS rules (only loaded in frontend/)
    ├── .env.example                 # Dummy Vite API key placeholder
    ├── .oxlintrc.json               # Oxlint config
    └── src/                         # Strict TS + useReducer + OpenAPI generated types
```

---

## Option A: Start a New Project from This Template

```bash
# 1. Backend setup
cd backend
cp .env.example .env
uv sync

# 2. Frontend setup
cd ../frontend
cp .env.example .env
npm install

# 3. Enable fast Git pre-commit guard, sync TS types, and run full verification
cd ..
git config core.hooksPath .githooks
python scripts/sync_types.py
python scripts/check.py

# Optional: Run Postgres Alembic migrations when DATABASE_URL is set
cd backend && uv run alembic upgrade head
```

Run locally in two terminals:
```bash
# Terminal 1 (Backend on :8000)
cd backend && uv run uvicorn app.main:app --reload

# Terminal 2 (Frontend on :5173 with /api proxy)
cd frontend && npm run dev
```

---

## Option B: Drop the Agent Kit Into Any Existing Project

Run the included installer (never overwrites existing files unless `--force` is passed):
```bash
# Drop rules, skills, hooks, pre-commit guard, and scripts into an existing repo
python scripts/install_kit.py /path/to/your-project --mode harness

# Include the Tinyproxy-isolated Docker Compose sandbox as well
python scripts/install_kit.py /path/to/your-project --mode docker

# Copy the complete starter (harness + Docker sandbox + FastAPI + React/TS + CI)
python scripts/install_kit.py /path/to/new-project --mode full
```

---

## How This Template Minimizes AI Usage Costs

1. **Progressive disclosure**: Root `AGENTS.md` stays short; detailed runbooks live in `.agents/skills/*/SKILL.md` and load only when triggered.
2. **Scoped rules**: `backend/AGENTS.md` and `frontend/AGENTS.md` prevent unrelated stack guidelines from consuming prompt tokens.
3. **Deterministic guards at zero token cost**: `ruff` (including `D` docstrings and `S` security), `ty`, `oxlint`, `tsc`, `scripts/sync_types.py`, and `.agents/hooks.json` enforce standards locally instead of burning LLM turns.
4. **Targeted, low-noise test runs**: Pytest defaults to `-q --tb=short`; `flexible-tdd` caps test file size and discourages bloated micro-tests.
