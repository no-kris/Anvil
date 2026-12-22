---
name: sync-api-types
description: >-
  Regenerate frontend TypeScript API types directly from the FastAPI OpenAPI
  schema without running a live server. Use whenever backend Pydantic schemas
  or FastAPI routes change.
---

# Sync Backend Schemas -> Frontend TypeScript Types

Never duplicate Pydantic schemas in TypeScript by hand. FastAPI emits an
OpenAPI 3.1 spec directly from your `Annotated` and Pydantic models, and
`openapi-typescript` compiles it into `frontend/src/types/api.generated.ts`.

## Steps

1. Run the one-command sync from the repository root:
   ```bash
   python scripts/sync_types.py
   ```
   This exports `create_app().openapi()` offline via `uv` and runs
   `openapi-typescript` to update `frontend/src/types/api.generated.ts`.

2. If you added a new schema, add a one-line alias in `frontend/src/types/api.ts`:
   ```ts
   export type Widget = components["schemas"]["WidgetRead"];
   ```

3. Verify the frontend compiles cleanly against the updated contract:
   ```bash
   cd frontend && npm run typecheck
   ```

4. Check drift without modifying files (CI mode):
   ```bash
   python scripts/sync_types.py --check
   ```
