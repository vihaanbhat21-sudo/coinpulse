export type TransactionType = "income" | "expense";

export interface Transaction {
  id: number;
  type: TransactionType;
  amount: number;
  category: string;
  description: string;
  date: string; // YYYY-MM-DD
  created_at: string;
}

export interface TransactionInput {
  type: TransactionType;
  amount: number;
  category: string;
  description: string;
  date: string;
}

export interface CategoryBreakdown {
  category: string;
  amount: number;
}

export interface TimePoint {
  period: string; // YYYY-MM
  income: number;
  expense: number;
}

export interface Summary {
  balance: number;
  totalIncome: number;
  totalExpenses: number;
  byCategory: CategoryBreakdown[];
  overTime: TimePoint[];
}

export interface TransactionFilters {
  category?: string;
  type?: TransactionType;
  start_date?: string;
  end_date?: string;
}
