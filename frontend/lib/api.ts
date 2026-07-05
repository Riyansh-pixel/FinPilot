export const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export type User = {
  id: number;
  name: string;
  persona: string;
  age: number;
  city: string;
};

export type AgentRun = {
  id: number;
  user_id: number;
  created_at: string;
  spending: { top_categories: { category: string; amount: number }[]; monthly_savings: number; insights: string[] };
  patterns: { patterns: string[]; behavior: string[] };
  goals: { goals: { name: string; target_amount: number; timeline_months: number }[] };
  products: { recommendations: { name: string; category: string; reason: string; confidence: number }[] };
  engagement: { notifications: string[] };
  financial_score: { score: number; savings_rate: number; expense_ratio: number; emergency_fund_months: number; goal_progress: number };
};

export type Dashboard = {
  user: User;
  monthly_income: number;
  monthly_expenses: number;
  savings: number;
  spending_breakdown: { category: string; amount: number }[];
  monthly_trend: { month: string; income: number; expenses: number; savings: number }[];
  financial_score: AgentRun["financial_score"];
  latest_agent_run: AgentRun | null;
};

export async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

