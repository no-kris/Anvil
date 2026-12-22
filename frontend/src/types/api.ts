/**
 * Ergonomic aliases built strictly on top of OpenAPI-generated types.
 * Never hand-duplicate backend Pydantic schemas here — run `python scripts/sync_types.py`.
 */
import type { components } from "./api.generated";

export type HealthResponse = components["schemas"]["HealthResponse"];
export type Item = components["schemas"]["ItemRead"];
export type ItemCreatePayload = components["schemas"]["ItemCreate"];
export type ItemListResponse = components["schemas"]["ItemListResponse"];
