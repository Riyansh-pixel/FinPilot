"use client";

import { useState } from "react";
import { Send } from "lucide-react";

import { PageShell } from "@/components/page-shell";
import { UserSelector } from "@/components/user-selector";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { API_BASE } from "@/lib/api";

type Message = {
  role: "user" | "assistant";
  content: string;
};

const prompts = ["How much did I spend this month?", "What goals should I create?", "Which product is best for me?", "How can I save more?"];

export default function ChatPage() {
  const [userId, setUserId] = useState(1);
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<Message[]>([
    { role: "assistant", content: "Ask me about spending, goals, products, or ways to improve your financial wellness score." },
  ]);

  async function send(text = input) {
    if (!text.trim()) return;
    setMessages((current) => [...current, { role: "user", content: text }]);
    setInput("");
    const response = await fetch(`${API_BASE}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user_id: userId, message: text }),
    });
    const data = await response.json();
    setMessages((current) => [...current, { role: "assistant", content: data.answer }]);
  }

  return (
    <PageShell
      title="Financial Wellness Chat"
      subtitle="Chat grounded in outputs from all agents and the local product knowledge base."
      action={<UserSelector value={userId} onChange={setUserId} />}
    >
      <Card className="max-w-4xl">
        <CardHeader>
          <CardTitle>FinPilot Assistant</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex flex-wrap gap-2">
            {prompts.map((prompt) => (
              <Button key={prompt} variant="outline" onClick={() => send(prompt)}>
                {prompt}
              </Button>
            ))}
          </div>
          <div className="h-[460px] space-y-3 overflow-auto rounded-md border bg-muted/40 p-4">
            {messages.map((message, index) => (
              <div key={`${message.role}-${index}`} className={message.role === "user" ? "text-right" : "text-left"}>
                <div
                  className={
                    message.role === "user"
                      ? "ml-auto inline-block max-w-[80%] rounded-md bg-primary px-4 py-3 text-sm text-primary-foreground"
                      : "inline-block max-w-[80%] rounded-md border bg-white px-4 py-3 text-sm"
                  }
                >
                  {message.content}
                </div>
              </div>
            ))}
          </div>
          <div className="flex gap-2">
            <input
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter") send();
              }}
              className="h-11 flex-1 rounded-md border bg-white px-3 text-sm"
              placeholder="Ask about monthly spend, goals, products, or saving more"
            />
            <Button onClick={() => send()} size="icon" aria-label="Send message">
              <Send size={18} />
            </Button>
          </div>
        </CardContent>
      </Card>
    </PageShell>
  );
}
