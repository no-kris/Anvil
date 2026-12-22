import type { Item } from "../../types/api";

export type LoadStatus = "idle" | "loading" | "ready" | "error";

export interface ItemsState {
  status: LoadStatus;
  items: Item[];
  submitting: boolean;
  error: string | null;
}

export type ItemsAction =
  | { type: "load_start" }
  | { type: "load_success"; items: Item[] }
  | { type: "load_error"; message: string }
  | { type: "submit_start" }
  | { type: "create_success"; item: Item }
  | { type: "delete_success"; itemId: string }
  | { type: "mutation_error"; message: string };

export const initialItemsState: ItemsState = {
  status: "idle",
  items: [],
  submitting: false,
  error: null,
};

export function itemsReducer(state: ItemsState, action: ItemsAction): ItemsState {
  switch (action.type) {
    case "load_start":
      return { ...state, status: "loading", error: null };
    case "load_success":
      return { ...state, status: "ready", items: action.items, error: null };
    case "load_error":
      return { ...state, status: "error", error: action.message };
    case "submit_start":
      return { ...state, submitting: true, error: null };
    case "create_success":
      return {
        ...state,
        status: "ready",
        submitting: false,
        items: [...state.items, action.item],
        error: null,
      };
    case "delete_success":
      return {
        ...state,
        submitting: false,
        items: state.items.filter((item) => item.id !== action.itemId),
        error: null,
      };
    case "mutation_error":
      return { ...state, submitting: false, error: action.message };
  }
}
