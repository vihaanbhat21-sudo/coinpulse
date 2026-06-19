import type {
  Summary,
  Transaction,
  TransactionFilters,
  TransactionInput,
} from "./types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    cache: "no-store",
    ...init,
  });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body?.detail ?? detail;
    } catch {
      // body wasn't JSON; keep statusText
    }
    throw new Error(`Request failed (${res.status}): ${detail}`);
  }

  if (res.status === 204) {
    return undefined as T;
  }
  return res.json() as Promise<T>;
}

function buildQuery(filters: TransactionFilters): string {
  const params = new URLSearchParams();
  if (filters.category) params.set("category", filters.category);
  if (filters.type) params.set("type", filters.type);
  if (filters.start_date) params.set("start_date", filters.start_date);
  if (filters.end_date) params.set("end_date", filters.end_date);
  const qs = params.toString();
  return qs ? `?${qs}` : "";
}

export const api = {
  baseUrl: API_BASE_URL,

  listTransactions(filters: TransactionFilters = {}): Promise<Transaction[]> {
    return request<Transaction[]>(`/api/transactions${buildQuery(filters)}`);
  },

  createTransaction(input: TransactionInput): Promise<Transaction> {
    return request<Transaction>("/api/transactions", {
      method: "POST",
      body: JSON.stringify(input),
    });
  },

  updateTransaction(id: number, input: TransactionInput): Promise<Transaction> {
    return request<Transaction>(`/api/transactions/${id}`, {
      method: "PUT",
      body: JSON.stringify(input),
    });
  },

  deleteTransaction(id: number): Promise<void> {
    return request<void>(`/api/transactions/${id}`, { method: "DELETE" });
  },

  getSummary(): Promise<Summary> {
    return request<Summary>("/api/summary");
  },
};
