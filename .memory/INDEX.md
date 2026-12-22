# Project Memory Index

Read this index **on demand** before proposing architectural changes, adding
dependencies, or reversing established patterns. Open only the specific file
relevant to your task.

## Rules
- Record **why** (durable decisions & external constraints), never **what** (the code is the source of truth).
- Never use `.memory/` as a session diary or task log.
- Keep each ADR **<= 80 lines**; mark replaced decisions `Superseded by ADR-XXXX`.

## Architecture Decision Records (`decisions/`)

| ID | Title | Status | Summary |
| :--- | :--- | :--- | :--- |
| [0000](./decisions/0000-template.md) | ADR Template | Template | Copy when recording a new architectural decision |
| [0001](./decisions/0001-openapi-single-source-of-truth.md) | OpenAPI Single Source of Truth | Accepted | FastAPI schemas generate TS types via `openapi-typescript` |
| [0002](./decisions/0002-react-usereducer-no-redux.md) | React `useReducer` Over Redux | Accepted | Keep frontend state lean with `useState`, `useReducer`, and custom hooks |
| [0003](./decisions/0003-tinyproxy-isolated-sandbox.md) | Tinyproxy-Isolated Agent Sandbox | Accepted | Run agent CLI on `internal-net` behind default-deny Tinyproxy allowlist |

## External & Domain References (`references/`)

- [references/README.md](./references/README.md) — Guidelines for storing stable third-party API quirks & constraints (never secrets).
