---
name: flexible-tdd
description: >-
  Flexible, risk-based Test-Driven Development workflow for Python/FastAPI and
  React/TypeScript. Use when implementing features, fixing bugs, or refactoring
  behavior without creating bloated test files.
---

# Flexible TDD Workflow

Match test discipline to the risk of the change so tests stay fast, readable,
and high-signal.

## Step 1: Triage the Task

| Change Type | Mode | What to Test |
| :--- | :--- | :--- |
| Business logic, API contracts, auth/rate-limits, reducers, bug fixes | **Strict TDD** (Red -> Green -> Refactor) | Inputs/outputs, error status codes, security boundaries, state transitions |
| UI layout wiring, exploratory spikes | **Test-After** | Add concise behavioral tests once the shape settles |
| Copy tweaks, CSS polish, static docs | **Skip Tests** | Run existing lint/type checks only |

## Step 2: Red -> Green -> Refactor (Tight Loop)

1. **Red (Write minimal failing test first)**
   - Write 2–5 focused test cases covering the happy path, key validation/error
     path, and any security boundary (e.g., auth failure, rate limit).
   - Run **only that single test file** with compact output:
     - Backend: `uv run pytest tests/test_<target>.py -q --tb=short`
     - Frontend: `npx vitest run src/features/<target>/<file>.test.ts`
   - Confirm it fails for the expected reason.
2. **Green (Minimal clean implementation)**
   - Implement the smallest clean code following `backend/AGENTS.md` or
     `frontend/AGENTS.md`.
   - Re-run the single targeted test file until green.
3. **Refactor (Keep it readable)**
   - Extract helpers or factories only if duplication or length hurts clarity.
   - Check file budgets: production **<= 250 lines**, test **<= 200 lines**.
   - Run full linters/typecheckers once (`python scripts/check.py`).

## Anti-Bloat Checklist

- Use `pytest.mark.parametrize` (Python) or `it.each` (Vitest) for boundary inputs.
- Never assert private method calls, internal variable names, or library internals.
- Never hit real external APIs—use `httpx.MockTransport` or typed stubs.
- If a test file approaches 200 lines, split by feature/contract rather than piling on.
