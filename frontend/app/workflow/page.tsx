"use client";

import { useEffect, useState } from "react";
import { ArrowRight, Bot, BrainCircuit, CreditCard, MessageSquareText, Target } from "lucide-react";

import { PageShell } from "@/components/page-shell";
import { UserSelector } from "@/components/user-selector";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AgentRun, fetchJson } from "@/lib/api";

const nodes = [
  { key: "spending", label: "Spending Agent", icon: BrainCircuit },
  { key: "patterns", label: "Pattern Agent", icon: Bot },
  { key: "goals", label: "Goal Agent", icon: Target },
  { key: "products", label: "Product Agent", icon: CreditCard },
  { key: "engagement", label: "Engagement Agent", icon: MessageSquareText },
] as const;

export default function WorkflowPage() {
  const [userId, setUserId] = useState(1);
  const [run, setRun] = useState<AgentRun | null>(null);

  function refresh() {
    fetchJson<AgentRun>(`/api/agents/run/${userId}`, { method: "POST" }).then(setRun);
  }

  useEffect(() => {
    fetchJson<AgentRun>(`/api/agents/latest/${userId}`)
      .then(setRun)
      .catch(refresh);
  }, [userId]);

  return (
    <PageShell
      title="Agent Workflow"
      subtitle="LangGraph StateGraph execution from spending intelligence to proactive engagement."
      action={
        <div className="flex gap-2">
          <UserSelector value={userId} onChange={setUserId} />
          <Button onClick={refresh}>Run Agents</Button>
        </div>
      }
    >
      <div className="mb-6 flex flex-wrap items-center gap-2">
        {nodes.map((node, index) => (
          <div key={node.key} className="flex items-center gap-2">
            <div className="flex min-h-24 w-40 flex-col items-center justify-center rounded-lg border bg-white p-3 text-center">
              <node.icon className="mb-2 text-primary" size={22} />
              <div className="text-sm font-medium">{node.label}</div>
            </div>
            {index < nodes.length - 1 && <ArrowRight className="text-muted-foreground" size={18} />}
          </div>
        ))}
      </div>

      {run && (
        <div className="grid gap-4 xl:grid-cols-2">
          {nodes.map((node) => (
            <Card key={node.key}>
              <CardHeader>
                <CardTitle>{node.label} Output</CardTitle>
              </CardHeader>
              <CardContent>
                <pre className="max-h-72 overflow-auto rounded-md bg-slate-950 p-4 text-xs text-slate-50">
                  {JSON.stringify(run[node.key], null, 2)}
                </pre>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </PageShell>
  );
}

