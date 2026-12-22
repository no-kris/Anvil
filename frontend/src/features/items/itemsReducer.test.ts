import { describe, expect, it } from "vitest";
import type { Item } from "../../types/api";
import { initialItemsState, itemsReducer } from "./itemsReducer";

const sampleItem: Item = {
  id: "abc123",
  name: "Starter Item",
  summary: "Typed directly from FastAPI OpenAPI",
  created_at: "2026-01-01T00:00:00Z",
};

describe("itemsReducer", () => {
  it("transitions through load_start -> load_success", () => {
    const loading = itemsReducer(initialItemsState, { type: "load_start" });
    expect(loading.status).toBe("loading");

    const ready = itemsReducer(loading, { type: "load_success", items: [sampleItem] });
    expect(ready.status).toBe("ready");
    expect(ready.items).toEqual([sampleItem]);
  });

  it("appends created item and removes deleted item cleanly", () => {
    const created = itemsReducer(initialItemsState, {
      type: "create_success",
      item: sampleItem,
    });
    expect(created.items).toHaveLength(1);
    expect(created.submitting).toBe(false);

    const deleted = itemsReducer(created, { type: "delete_success", itemId: sampleItem.id });
    expect(deleted.items).toHaveLength(0);
  });

  it("records error and clears submitting flag on mutation_error", () => {
    const submitting = itemsReducer(initialItemsState, { type: "submit_start" });
    const failed = itemsReducer(submitting, {
      type: "mutation_error",
      message: "API key rejected",
    });
    expect(failed.submitting).toBe(false);
    expect(failed.error).toBe("API key rejected");
  });
});
