---
name: frontend-react-ts
description: >-
  Runbook for building React/TypeScript features with strict typing,
  OpenAPI-generated types, useReducer state machines (no Redux), safe API
  fetching, and concise Vitest tests. Use for frontend feature work.
---

# React / TypeScript Engineering Runbook

## 1. Use Generated Backend Types (Never Duplicate)

- Import API schemas from `src/types/api.ts` (thin aliases over
  `src/types/api.generated.ts`).
- If a backend schema or endpoint changed, run `python scripts/sync_types.py`
  first—never manually edit `api.generated.ts`.

## 2. State Management Without Redux

Choose the simplest tool that fits:
1. **`useState`**: Simple isolated toggle, input, or local UI flag.
2. **`useReducer`**: Multi-field workflows, async fetch/submit lifecycles, or
   state machines with interdependent transitions.
   - Model `State` and `Action` as discriminated unions.
   - Keep the reducer a pure exported function (`<feature>Reducer.ts`) so it is
     trivially unit-testable without DOM rendering.
3. **Custom hooks (`use<Feature>.ts`)**: Orchestrate `useReducer`, `apiClient`,
   and `AbortController` cleanup.
4. **React Context**: Only for low-churn cross-cutting state (auth/theme).

## 3. Prevent API Spamming in React

- Always pass `controller.signal` into `apiClient` inside `useEffect` and call
  `controller.abort()` in the cleanup function.
- Disable submit buttons while `state.submitting` is `true` so double-clicks
  never fire duplicate mutations.
- Avoid putting unstable inline objects/functions into `useEffect` dependencies.

## 4. Keep Components Readable (<= 200 lines)

- Split data/state hooks from presentation components.
- Prefer early returns for `loading` / `error` / `empty` states.
- Use semantic HTML (`<form>`, `<button type="submit">`, `<label htmlFor>`).

## 5. Verification

1. Run targeted test: `npx vitest run src/features/<feature>/<file>.test.ts`
2. Run full frontend gate: `npm run lint && npm run typecheck && npm run test`
