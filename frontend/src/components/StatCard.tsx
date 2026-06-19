import { formatCurrency } from "@/lib/format";

interface StatCardProps {
  label: string;
  value: number;
  accent: "balance" | "income" | "expense";
  icon: React.ReactNode;
}

const ACCENTS: Record<StatCardProps["accent"], string> = {
  balance: "from-indigo-500 to-violet-500",
  income: "from-emerald-500 to-teal-500",
  expense: "from-rose-500 to-red-500",
};

export function StatCard({ label, value, accent, icon }: StatCardProps) {
  return (
    <div className="relative overflow-hidden rounded-2xl border border-border bg-surface p-5 shadow-card">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-muted">{label}</p>
          <p
            className={`mt-2 text-2xl font-semibold tracking-tight sm:text-3xl ${
              accent === "balance" && value < 0 ? "text-negative" : ""
            }`}
          >
            {formatCurrency(value)}
          </p>
        </div>
        <div
          className={`flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br text-white ${ACCENTS[accent]}`}
        >
          {icon}
        </div>
      </div>
    </div>
  );
}
