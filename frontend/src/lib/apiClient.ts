import type { Item, ItemCreatePayload, ItemListResponse } from "../types/api";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "";
const DEFAULT_API_KEY = import.meta.env.VITE_API_KEY ?? "DUMMY_APP_API_KEY_REPLACE_ME";
const DEFAULT_TIMEOUT_MS = 8_000;

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

interface RequestOptions {
  method?: "GET" | "POST" | "DELETE";
  body?: unknown;
  signal?: AbortSignal;
  includeApiKey?: boolean;
}

async function requestJson<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), DEFAULT_TIMEOUT_MS);
  const onExternalAbort = () => controller.abort();
  options.signal?.addEventListener("abort", onExternalAbort, { once: true });

  try {
    const headers: Record<string, string> = {};
    if (options.body !== undefined) {
      headers["Content-Type"] = "application/json";
    }
    if (options.includeApiKey) {
      headers["X-API-Key"] = DEFAULT_API_KEY;
    }

    const method = options.method ?? "GET";
    const init: RequestInit = {
      method,
      headers,
      signal: controller.signal,
    };
    if (method !== "GET" && options.body !== undefined) {
      init.body = JSON.stringify(options.body);
    }

    const response = await fetch(`${API_BASE}${path}`, init);

    if (!response.ok) {
      throw new ApiError(response.status, `Request failed with status ${response.status}`);
    }
    if (response.status === 204) {
      return undefined as T;
    }
    return (await response.json()) as T;
  } finally {
    clearTimeout(timer);
    options.signal?.removeEventListener("abort", onExternalAbort);
  }
}

export interface ItemsApi {
  listItems: (signal?: AbortSignal) => Promise<ItemListResponse>;
  createItem: (payload: ItemCreatePayload) => Promise<Item>;
  deleteItem: (itemId: string) => Promise<void>;
}

export const apiClient: ItemsApi = {
  listItems: (signal) => requestJson<ItemListResponse>("/api/v1/items", { signal }),
  createItem: (payload) =>
    requestJson<Item>("/api/v1/items", {
      method: "POST",
      body: payload,
      includeApiKey: true,
    }),
  deleteItem: (itemId) =>
    requestJson<void>(`/api/v1/items/${encodeURIComponent(itemId)}`, {
      method: "DELETE",
      includeApiKey: true,
    }),
};
