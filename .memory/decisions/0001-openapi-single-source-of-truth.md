# ADR-0001: OpenAPI as Single Source of Truth for Frontend Types

- **Status**: Accepted
- **Date**: 2026-12-22

## Context
Maintaining duplicate Pydantic schemas in Python and TypeScript interfaces in
React causes silent contract drift and burns LLM tokens re-syncing types.

## Decision
Backend Pydantic v2 schemas and FastAPI routes own all API contracts.
`scripts/sync_types.py` exports `create_app().openapi()` offline and compiles it
via `openapi-typescript` into `frontend/src/types/api.generated.ts`. Hand-written
frontend aliases in `frontend/src/types/api.ts` must only reference generated
types. CI enforces freshness via `python scripts/sync_types.py --check`.

## Consequences
- **Benefits**: Zero manual type duplication, zero LLM tokens spent syncing DTOs,
  compile-time drift detection in `tsc` and GitHub Actions.
- **Trade-offs**: Every route must declare explicit `response_model` and
  `operation_id` so generated TypeScript symbols stay clean.
