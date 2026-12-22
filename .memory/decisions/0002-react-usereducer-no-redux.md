# ADR-0002: React `useReducer` and Custom Hooks Instead of Redux

- **Status**: Accepted
- **Date**: 2026-12-22

## Context
Heavy global state libraries like Redux add boilerplate, indirection, and token
overhead for typical CRUD and workflow frontends.

## Decision
Do not install Redux. Use React's built-in state primitives in ascending order:
1. Local `useState` for simple inputs and toggles.
2. `useReducer` with discriminated-union `State` and `Action` types for multi-step
   or async workflows (kept as pure, unit-testable functions).
3. Custom hooks encapsulating `useReducer`, `apiClient`, and `AbortController`.
4. React Context strictly for low-churn app-wide concerns (auth session, theme).

## Consequences
- **Benefits**: Minimal dependencies, readable components, fast pure reducer unit
  tests without DOM setup.
- **Trade-offs**: Complex cross-screen client caching should be evaluated via a
  new ADR before adding any external state library.
