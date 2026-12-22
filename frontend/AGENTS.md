# Frontend Rules (`frontend/` — React + TypeScript)

Read root `AGENTS.md` first. Load `.agents/skills/frontend-react-ts/SKILL.md` when adding new features, reducers, or API calls.

## 1. TypeScript & API Types (Single Source of Truth)

- **Never hand-write backend DTOs or API response interfaces.**
- All API types come from `src/types/api.generated.ts`, generated from FastAPI's OpenAPI schema via `python ../scripts/sync_types.py` (or `npm run gen:types`).
- Add ergonomic aliases in `src/types/api.ts` referencing `components["schemas"][...]` or `paths[...]`—never duplicate field lists.
- Keep `strict: true` and `noUncheckedIndexedAccess: true`. Never use `any`; narrow `unknown` explicitly and use discriminated unions for async/UI states.

## 2. React Best Practices (No Redux)

- **No Redux** or heavy global state stores.
- **State hierarchy**:
  1. Local `useState` for simple component state.
  2. `useReducer` with discriminated-union `State` and `Action` types for multi-field forms, async workflows, or state machines.
  3. Custom hooks (`useItems`, etc.) to encapsulate fetching, cancellation, and reducer orchestration.
  4. React Context only for low-churn app-wide concerns (theme, auth session).
- **Prevent API spamming**:
  - Always pass `AbortSignal` (`AbortController`) to `fetch` inside `useEffect` and abort on cleanup.
  - Guard user-triggered mutations against duplicate in-flight submits (disable submit while `status === "submitting"`).
  - Keep `useEffect` dependency arrays minimal and stable to avoid render loops.
- Keep components focused and composable (**<= 200 lines** per file).

## 3. Testing & Verification

- Keep test files **<= 200 lines**.
- Test pure reducer transitions directly (fast, zero DOM overhead) and test user-visible component behavior via `@testing-library/react` with mocked `apiClient` (never real network requests).
- Run: `npm run lint && npm run typecheck && npm run test`.
