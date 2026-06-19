"use client";

import type { Transaction } from "@/lib/types";
import { formatCurrency, formatDate } from "@/lib/format";

interface TransactionTableProps {
  transactions: Transaction[];
  onEdit: (txn: Transaction) => void;
  onDelete: (txn: Transaction) => void;
}

export function TransactionTable({
  transactions,
  onEdit,
  onDelete,
}: TransactionTableProps) {
  if (transactions.length === 0) {
    return (
      <div className="flex h-40 items-center justify-center text-sm text-muted">
        No transactions match these filters.
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-sm">
        <thead>
          <tr className="border-b border-border text-left text-xs uppercase tracking-wide text-muted">
            <th className="px-4 py-3 font-medium">Date</th>
            <th className="px-4 py-3 font-medium">Description</th>
            <th className="px-4 py-3 font-medium">Category</th>
            <th className="px-4 py-3 text-right font-medium">Amount</th>
            <th className="px-4 py-3 text-right font-medium">Actions</th>
          </tr>
        </thead>
        <tbody>
          {transactions.map((txn) => {
            const isIncome = txn.type === "income";
            return (
              <tr
                key={txn.id}
                className="border-b border-border/70 transition hover:bg-background"
              >
                <td className="whitespace-nowrap px-4 py-3 text-muted">
                  {formatDate(txn.date)}
                </td>
                <td className="px-4 py-3">
                  {txn.description || (
                    <span className="text-muted">—</span>
                  )}
                </td>
                <td className="px-4 py-3">
                  <span className="inline-flex items-center rounded-full bg-background px-2.5 py-0.5 text-xs font-medium text-foreground ring-1 ring-border">
                    {txn.category}
                  </span>
                </td>
                <td
                  className={`whitespace-nowrap px-4 py-3 text-right font-medium ${
                    isIncome ? "text-positive" : "text-negative"
                  }`}
                >
                  {isIncome ? "+" : "−"}
                  {formatCurrency(txn.amount)}
                </td>
                <td className="whitespace-nowrap px-4 py-3 text-right">
                  <button
                    onClick={() => onEdit(txn)}
                    className="rounded-lg px-2 py-1 text-xs font-medium text-brand transition hover:bg-brand/10"
                  >
                    Edit
                  </button>
                  <button
                    onClick={() => onDelete(txn)}
                    className="rounded-lg px-2 py-1 text-xs font-medium text-negative transition hover:bg-negative/10"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
