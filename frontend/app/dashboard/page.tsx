"use client";

import type { ReactNode } from "react";
import { useEffect, useState } from "react";
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { IndianRupee, PiggyBank, ReceiptText, TrendingUp } from "lucide-react";

import { PageShell } from "@/components/page-shell";
import { UserSelector } from "@/components/user-selector";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dashboard, fetchJson } from "@/lib/api";
import { formatInr } from "@/lib/utils";

const colors = ["#0077a3", "#22a06b", "#d97706", "#7c3aed", "#dc2626", "#64748b"];

export default function DashboardPage() {
  const [userId, setUserId] = useState(1);
  const [data, setData] = useState<Dashboard | null>(null);

  useEffect(() => {
    fetchJson<Dashboard>(`/api/dashboard/${userId}`).then(setData);
  }, [userId]);

  return (
    <PageShell
      title="Banking Dashboard"
      subtitle="Monthly cashflow, spending mix, savings capacity, and financial wellness score."
      action={<UserSelector value={userId} onChange={setUserId} />}
    >
      {data && (
        <div className="space-y-6">
          <section className="grid metric-grid gap-4">
            <Metric title="Monthly Income" value={formatInr(data.monthly_income)} icon={<IndianRupee size={18} />} />
            <Metric title="Monthly Expenses" value={formatInr(data.monthly_expenses)} icon={<ReceiptText size={18} />} />
            <Metric title="Savings" value={formatInr(data.savings)} icon={<PiggyBank size={18} />} />
            <Metric title="Financial Score" value={`${data.financial_score.score}/100`} icon={<TrendingUp size={18} />} />
          </section>

          <section className="grid gap-4 xl:grid-cols-[1.4fr_0.8fr]">
            <Card>
              <CardHeader>
                <CardTitle>Cashflow Trend</CardTitle>
              </CardHeader>
              <CardContent className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={data.monthly_trend}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip formatter={(value) => formatInr(Number(value))} />
                    <Area type="monotone" dataKey="income" stroke="#0077a3" fill="#bfdbfe" />
                    <Area type="monotone" dataKey="expenses" stroke="#dc2626" fill="#fecaca" />
                    <Area type="monotone" dataKey="savings" stroke="#22a06b" fill="#bbf7d0" />
                  </AreaChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Spending Breakdown</CardTitle>
              </CardHeader>
              <CardContent className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={data.spending_breakdown.slice(0, 6)} dataKey="amount" nameKey="category" innerRadius={58} outerRadius={100}>
                      {data.spending_breakdown.slice(0, 6).map((entry, index) => (
                        <Cell key={entry.category} fill={colors[index % colors.length]} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value) => formatInr(Number(value))} />
                  </PieChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </section>

          <section className="grid gap-4 xl:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Category Ranking</CardTitle>
              </CardHeader>
              <CardContent className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.spending_breakdown.slice(0, 8)}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="category" />
                    <YAxis />
                    <Tooltip formatter={(value) => formatInr(Number(value))} />
                    <Bar dataKey="amount" fill="#0077a3" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Agent Highlights</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {data.latest_agent_run?.engagement.notifications.map((item) => (
                  <div key={item} className="rounded-md border bg-muted/50 p-3 text-sm">
                    {item}
                  </div>
                ))}
              </CardContent>
            </Card>
          </section>
        </div>
      )}
    </PageShell>
  );
}

function Metric({ title, value, icon }: { title: string; value: string; icon: ReactNode }) {
  return (
    <Card>
      <CardContent className="flex items-center justify-between p-5">
        <div>
          <p className="text-sm text-muted-foreground">{title}</p>
          <p className="mt-2 text-2xl font-semibold">{value}</p>
        </div>
        <div className="flex h-10 w-10 items-center justify-center rounded-md bg-muted text-primary">{icon}</div>
      </CardContent>
    </Card>
  );
}
