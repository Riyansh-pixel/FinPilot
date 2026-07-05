import type { Metadata } from "next";
import type { ReactNode } from "react";
import Link from "next/link";
import { BarChart3, Bot, GitBranch, LayoutDashboard, Upload, WalletCards } from "lucide-react";

import "./globals.css";

export const metadata: Metadata = {
  title: "FinPilot",
  description: "Agentic AI Financial Wellness Platform",
};

const nav = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/upload", label: "Upload", icon: Upload },
  { href: "/insights", label: "Insights", icon: BarChart3 },
  { href: "/workflow", label: "Workflow", icon: GitBranch },
  { href: "/chat", label: "Chat", icon: Bot },
];

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <div className="flex min-h-screen">
          <aside className="hidden w-64 border-r bg-white lg:block">
            <div className="flex h-16 items-center gap-3 border-b px-6">
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-primary text-primary-foreground">
                <WalletCards size={22} />
              </div>
              <div>
                <div className="text-lg font-semibold">FinPilot</div>
                <div className="text-xs text-muted-foreground">Agentic wellness AI</div>
              </div>
            </div>
            <nav className="space-y-1 p-3">
              {nav.map((item) => (
                <Link
                  key={item.href}
                  href={item.href}
                  className="flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium text-slate-700 hover:bg-muted"
                >
                  <item.icon size={18} />
                  {item.label}
                </Link>
              ))}
            </nav>
          </aside>
          <main className="flex-1">
            <div className="border-b bg-white px-4 py-3 lg:hidden">
              <div className="flex items-center gap-2 font-semibold">
                <WalletCards size={20} />
                FinPilot
              </div>
              <div className="mt-3 flex gap-2 overflow-x-auto">
                {nav.map((item) => (
                  <Link key={item.href} href={item.href} className="rounded-md border px-3 py-2 text-xs">
                    {item.label}
                  </Link>
                ))}
              </div>
            </div>
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
