import { useCallback, useEffect, useReducer } from "react";
import { apiClient, type ItemsApi } from "../../lib/apiClient";
import type { ItemCreatePayload } from "../../types/api";
import { initialItemsState, itemsReducer } from "./itemsReducer";

function toErrorMessage(error: unknown, fallback: string): string {
  return error instanceof Error ? error.message : fallback;
}

export function useItems(api: ItemsApi = apiClient) {
  const [state, dispatch] = useReducer(itemsReducer, initialItemsState);

  useEffect(() => {
    const controller = new AbortController();
    dispatch({ type: "load_start" });

    api
      .listItems(controller.signal)
      .then((response) => {
        if (!controller.signal.aborted) {
          dispatch({ type: "load_success", items: response.items });
        }
      })
      .catch((error: unknown) => {
        if (!controller.signal.aborted) {
          dispatch({ type: "load_error", message: toErrorMessage(error, "Failed to load items") });
        }
      });

    return () => controller.abort();
  }, [api]);

  const createItem = useCallback(
    async (payload: ItemCreatePayload): Promise<boolean> => {
      if (state.submitting) return false;
      dispatch({ type: "submit_start" });
      try {
        const created = await api.createItem(payload);
        dispatch({ type: "create_success", item: created });
        return true;
      } catch (error: unknown) {
        dispatch({
          type: "mutation_error",
          message: toErrorMessage(error, "Failed to create item"),
        });
        return false;
      }
    },
    [api, state.submitting],
  );

  const deleteItem = useCallback(
    async (itemId: string): Promise<void> => {
      if (state.submitting) return;
      dispatch({ type: "submit_start" });
      try {
        await api.deleteItem(itemId);
        dispatch({ type: "delete_success", itemId });
      } catch (error: unknown) {
        dispatch({
          type: "mutation_error",
          message: toErrorMessage(error, "Failed to delete item"),
        });
      }
    },
    [api, state.submitting],
  );

  return { state, createItem, deleteItem };
}
