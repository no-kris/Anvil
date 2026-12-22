import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import type { ItemsApi } from "../../lib/apiClient";
import type { Item } from "../../types/api";
import { ItemsPanel } from "./ItemsPanel";

const existingItem: Item = {
  id: "item-1",
  name: "Alpha",
  summary: "First item",
  created_at: "2026-01-01T00:00:00Z",
};

describe("ItemsPanel", () => {
  it("loads existing items and adds a new item through the form", async () => {
    const user = userEvent.setup();
    const api: ItemsApi = {
      listItems: vi.fn().mockResolvedValue({ items: [existingItem], total: 1 }),
      createItem: vi.fn().mockResolvedValue({
        id: "item-2",
        name: "Beta",
        summary: "Added via form",
        created_at: "2026-01-02T00:00:00Z",
      }),
      deleteItem: vi.fn().mockResolvedValue(undefined),
    };

    render(<ItemsPanel api={api} />);

    expect(await screen.findByText("Alpha")).toBeInTheDocument();

    await user.type(screen.getByLabelText("Name"), "Beta");
    await user.type(screen.getByLabelText("Summary"), "Added via form");
    await user.click(screen.getByRole("button", { name: "Add Item" }));

    expect(await screen.findByText("Beta")).toBeInTheDocument();
    expect(api.createItem).toHaveBeenCalledWith({ name: "Beta", summary: "Added via form" });
  });

  it("displays an accessible alert when loading fails", async () => {
    const api: ItemsApi = {
      listItems: vi.fn().mockRejectedValue(new Error("Backend unreachable")),
      createItem: vi.fn(),
      deleteItem: vi.fn(),
    };

    render(<ItemsPanel api={api} />);
    expect(await screen.findByRole("alert")).toHaveTextContent("Backend unreachable");
  });
});
