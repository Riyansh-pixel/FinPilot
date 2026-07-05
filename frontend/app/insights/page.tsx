"use client";

import { useEffect, useState } from "react";
import { Target, WalletCards, Zap } from "lucide-react";

import { PageShell } from "@/components/page-shell";
import { UserSelector } from "@/components/user-selector";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AgentRun, fetchJson } from "@/lib/api";
import { formatInr } from "@/lib/utils";

export default function InsightsPage() {
  const [userId, setUserId] = useState(1);
  const [run, setRun] = useState<AgentRun | null>(null);

  useEffect(() => {
    fetchJson<AgentRun>(`/api/agents/latest/${userId}`)
      .then(setRun)
      .catch(() => fetchJson<AgentRun>(`/api/agents/run/${userId}`, { method: "POST" }).then(setRun));
  }, [userId]);

  return (
    <PageShell
      title="Financial Insights"
      subtitle="Agent-generated spend intelligence, behavior patterns, goals, and product recommendations."
      action={<UserSelector value={userId} onChange={setUserId} />}
    >
      {run && (
        <div className="grid gap-4 xl:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Spending Intelligence</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="text-3xl font-semibold">{formatInr(run.spending.monthly_savings)}</div>
              <div className="text-sm text-muted-foreground">Monthly savings</div>
              {run.spending.insights.map((item) => (
                <Insight key={item} text={item} />
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Patterns and Behavior</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {[...run.patterns.patterns, ...run.patterns.behavior].map((item) => (
                <Insight key={item} text={item} />
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Target size={18} /> Goal Plan
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {run.goals.goals.map((goal) => (
                <div key={goal.name} className="rounded-md border p-3">
                  <div className="font-medium">{goal.name}</div>
                  <div className="mt-1 text-sm text-muted-foreground">
                    {formatInr(goal.target_amount)} target in {goal.timeline_months} months
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <WalletCards size={18} /> Product Recommendations
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {run.products.recommendations.map((product) => (
                <div key={product.name} className="rounded-md border p-3">
                  <div className="flex items-center justify-between gap-3">
                    <div className="font-medium">{product.name}</div>
                    <div className="rounded-md bg-muted px-2 py-1 text-xs">{product.category}</div>
                  </div>
                  <p className="mt-2 text-sm text-muted-foreground">{product.reason}</p>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>
      )}
    </PageShell>
  );
}

function Insight({ text }: { text: string }) {
  return (
    <div className="flex gap-3 rounded-md border bg-white p-3 text-sm">
      <Zap className="mt-0.5 shrink-0 text-primary" size={16} />
      <span>{text}</span>
    </div>
  );
}
