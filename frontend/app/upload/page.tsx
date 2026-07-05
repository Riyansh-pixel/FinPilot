"use client";

import { useState } from "react";
import { FileUp, Loader2 } from "lucide-react";

import { PageShell } from "@/components/page-shell";
import { UserSelector } from "@/components/user-selector";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { API_BASE } from "@/lib/api";

export default function UploadPage() {
  const [userId, setUserId] = useState(1);
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);

  async function upload() {
    if (!file) return;
    setLoading(true);
    setStatus("");
    const form = new FormData();
    form.append("file", file);
    const response = await fetch(`${API_BASE}/api/transactions/upload?user_id=${userId}`, {
      method: "POST",
      body: form,
    });
    setLoading(false);
    if (!response.ok) {
      setStatus(await response.text());
      return;
    }
    const result = await response.json();
    setStatus(`Imported ${result.inserted} transactions and triggered a fresh agent run.`);
  }

  return (
    <PageShell
      title="Transaction Upload"
      subtitle="Import customer CSV transactions and immediately refresh the agent intelligence layer."
      action={<UserSelector value={userId} onChange={setUserId} />}
    >
      <Card className="max-w-2xl">
        <CardHeader>
          <CardTitle>CSV Import</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="rounded-md border border-dashed bg-white p-6">
            <input
              type="file"
              accept=".csv"
              className="block w-full text-sm"
              onChange={(event) => setFile(event.target.files?.[0] ?? null)}
            />
            <p className="mt-3 text-sm text-muted-foreground">Expected columns: date, description, category, amount, type.</p>
          </div>
          <Button onClick={upload} disabled={!file || loading}>
            {loading ? <Loader2 className="animate-spin" size={18} /> : <FileUp size={18} />}
            Upload and Analyze
          </Button>
          {status && <div className="rounded-md border bg-muted p-3 text-sm">{status}</div>}
        </CardContent>
      </Card>
    </PageShell>
  );
}

