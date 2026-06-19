"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "@/lib/api";
import type {
  Summary,
  Transaction,
  TransactionFilters,
  TransactionInput,
  TransactionType,
} from "@/lib/types";
import { StatCard } from "@/components/StatCard";
import { CategoryDonut } from "@/components/CategoryDonut";
import { SpendingChart } from "@/components/SpendingChart";
import { TransactionTable } from "@/components/TransactionTable";
import { TransactionModal } from "@/components/TransactionModal";

const WalletIcon = (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M19 7V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-2" />
    <path d="M16 12h5v-3h-5a1.5 1.5 0 0 0 0 3Z" />
  </svg>
);
const ArrowUpIcon = (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M12 19V5" /><path d="m5 12 7-7 7 7" />
  </svg>
);
const ArrowDownIcon = (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M12 5v14" /><path d="m19 12-7 7-7-7" />
  </svg>
);

export default function DashboardPage() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [typeFilter, setTypeFilter] = useState<TransactionType | "all">("all");
  const [categoryFilter, setCategoryFilter] = useState<string>("all");

  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Transaction | null>(null);

  const filters = useMemo<TransactionFilters>(() => {
    const f: TransactionFilters = {};
    if (typeFilter !== "all") f.type = typeFilter;
    if (categoryFilter !== "all") f.category = categoryFilter;
    return f;
  }, [typeFilter, categoryFilter]);

  const loadTransactions = useCallback(async () => {
    const list = await api.listTransactions(filters);
    setTransactions(list);
  }, [filters]);

  const loadAll = useCallback(async () => {
    setError(null);
    try {
      const [s, list] = await Promise.all([
        api.getSummary(),
        api.listTransactions(filters),
      ]);
      setSummary(s);
      setTransactions(list);
    } catch (err) {
      setError(
        err instanceof Error
          ? `${err.message}. Is the API running at ${api.baseUrl}?`
          : "Failed to load data.",
      );
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  // Build the category dropdown from the full summary so options are stable.
  const categoryOptions = useMemo(() => {
    const set = new Set<string>();
    summary?.byCategory.forEach((c) => set.add(c.category));
    transactions.forEach((t) => set.add(t.category));
    return Array.from(set).sort();
  }, [summary, transactions]);

  async function handleSubmit(input: TransactionInput) {
    if (editing) {
      await api.updateTransaction(editing.id, input);
    } else {
      await api.createTransaction(input);
    }
    await Promise.all([loadTransactions(), refreshSummary()]);
  }

  async function refreshSummary() {
    const s = await api.getSummary();
    setSummary(s);
  }

  async function handleDelete(txn: Transaction) {
    if (!confirm(`Delete "${txn.description || txn.category}"?`)) return;
    await api.deleteTransaction(txn.id);
    await Promise.all([loadTransactions(), refreshSummary()]);
  }

  function openAdd() {
    setEditing(null);
    setModalOpen(true);
  }

  function openEdit(txn: Transaction) {
    setEditing(txn);
    setModalOpen(true);
  }

  return (
    <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      <header className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-500 text-white">
            {WalletIcon}
          </div>
          <div>
            <h1 className="text-2xl font-bold tracking-tight">CoinPulse</h1>
            <p className="text-sm text-muted">Your personal finance pulse.</p>
          </div>
        </div>
        <button
          onClick={openAdd}
          className="inline-flex items-center justify-center gap-2 rounded-xl bg-brand px-4 py-2.5 text-sm font-semibold text-white shadow-card transition hover:bg-brand-dark"
        >
          <span className="text-lg leading-none">+</span> Add transaction
        </button>
      </header>

      {error && (
        <div className="mt-6 rounded-xl border border-negative/30 bg-negative/10 px-4 py-3 text-sm text-negative">
          {error}
        </div>
      )}

      {loading ? (
        <div className="mt-16 text-center text-muted">Loading dashboard…</div>
      ) : (
        <>
          <section className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
            <StatCard
              label="Balance"
              value={summary?.balance ?? 0}
              accent="balance"
              icon={WalletIcon}
            />
            <StatCard
              label="Total income"
              value={summary?.totalIncome ?? 0}
              accent="income"
              icon={ArrowUpIcon}
            />
            <StatCard
              label="Total expenses"
              value={summary?.totalExpenses ?? 0}
              accent="expense"
              icon={ArrowDownIcon}
            />
          </section>

          <section className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-5">
            <div className="rounded-2xl border border-border bg-surface p-5 shadow-card lg:col-span-2">
              <h2 className="text-sm font-semibold text-muted">
                Expenses by category
              </h2>
              <div className="mt-2">
                <CategoryDonut data={summary?.byCategory ?? []} />
              </div>
            </div>
            <div className="rounded-2xl border border-border bg-surface p-5 shadow-card lg:col-span-3">
              <h2 className="text-sm font-semibold text-muted">
                Income vs. expenses over time
              </h2>
              <div className="mt-2">
                <SpendingChart data={summary?.overTime ?? []} />
              </div>
            </div>
          </section>

          <section className="mt-6 rounded-2xl border border-border bg-surface shadow-card">
            <div className="flex flex-col gap-3 border-b border-border p-5 sm:flex-row sm:items-center sm:justify-between">
              <h2 className="text-base font-semibold">Transactions</h2>
              <div className="flex flex-wrap gap-2">
                <select
                  value={typeFilter}
                  onChange={(e) =>
                    setTypeFilter(e.target.value as TransactionType | "all")
                  }
                  className="rounded-xl border border-border bg-background px-3 py-2 text-sm outline-none focus:border-brand"
                  aria-label="Filter by type"
                >
                  <option value="all">All types</option>
                  <option value="income">Income</option>
                  <option value="expense">Expense</option>
                </select>
                <select
                  value={categoryFilter}
                  onChange={(e) => setCategoryFilter(e.target.value)}
                  className="rounded-xl border border-border bg-background px-3 py-2 text-sm outline-none focus:border-brand"
                  aria-label="Filter by category"
                >
                  <option value="all">All categories</option>
                  {categoryOptions.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <TransactionTable
              transactions={transactions}
              onEdit={openEdit}
              onDelete={handleDelete}
            />
          </section>
        </>
      )}

      <TransactionModal
        open={modalOpen}
        editing={editing}
        onClose={() => setModalOpen(false)}
        onSubmit={handleSubmit}
      />

      <footer className="mt-10 text-center text-xs text-muted">
        Built with FastAPI · Next.js · Recharts
      </footer>
    </main>
  );
}
