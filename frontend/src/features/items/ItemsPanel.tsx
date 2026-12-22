import { useState, type FormEvent } from "react";
import type { ItemsApi } from "../../lib/apiClient";
import { useItems } from "./useItems";

interface ItemsPanelProps {
  api?: ItemsApi;
}

export function ItemsPanel({ api }: ItemsPanelProps) {
  const { state, createItem, deleteItem } = useItems(api);
  const [name, setName] = useState("");
  const [summary, setSummary] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = name.trim();
    if (!trimmed) return;

    const ok = await createItem({ name: trimmed, summary: summary.trim() });
    if (ok) {
      setName("");
      setSummary("");
    }
  }

  return (
    <section aria-label="Items Manager">
      <h1>Items</h1>

      <form onSubmit={handleSubmit}>
        <div>
          <label htmlFor="item-name">Name</label>
          <input
            id="item-name"
            type="text"
            value={name}
            onChange={(event) => setName(event.target.value)}
            maxLength={100}
            required
          />
        </div>
        <div>
          <label htmlFor="item-summary">Summary</label>
          <input
            id="item-summary"
            type="text"
            value={summary}
            onChange={(event) => setSummary(event.target.value)}
            maxLength={280}
          />
        </div>
        <button type="submit" disabled={state.submitting}>
          {state.submitting ? "Saving..." : "Add Item"}
        </button>
      </form>

      {state.error && <p role="alert">{state.error}</p>}
      {state.status === "loading" && <p>Loading items...</p>}
      {state.status === "ready" && state.items.length === 0 && <p>No items yet.</p>}

      <ul>
        {state.items.map((item) => (
          <li key={item.id}>
            <strong>{item.name}</strong>
            {item.summary && <span> — {item.summary}</span>}{" "}
            <button
              type="button"
              onClick={() => void deleteItem(item.id)}
              disabled={state.submitting}
            >
              Delete
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
