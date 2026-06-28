import { createFileRoute } from "@tanstack/react-router";
import { AppShell } from "@/components/app-shell";
import { visitors } from "@/lib/mock-data";
import { UserPlus, LogIn, LogOut, Package } from "lucide-react";
import { useState } from "react";

export const Route = createFileRoute("/visitors")({
  head: () => ({
    meta: [
      { title: "Visitors — Sahkar" },
      { name: "description", content: "Track visitors, deliveries and recurring helpers." },
    ],
  }),
  component: VisitorsPage,
});

const TABS = [
  { id: "today", label: "Today" },
  { id: "expected", label: "Expected" },
  { id: "passes", label: "Passes" },
] as const;

function VisitorsPage() {
  const [tab, setTab] = useState<(typeof TABS)[number]["id"]>("today");

  return (
    <AppShell title="Visitors" subtitle="Gate · Deliveries · Passes">
      <button className="mt-2 flex w-full items-center justify-center gap-2 rounded-2xl border border-dashed border-primary/40 bg-primary/5 px-4 py-4 text-sm font-semibold text-primary transition hover:bg-primary/10">
        <UserPlus className="h-4 w-4" /> Pre-approve a visitor
      </button>

      <div className="mt-5 flex gap-1 rounded-2xl bg-secondary p-1">
        {TABS.map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`flex-1 rounded-xl px-3 py-2 text-sm font-medium transition ${
              tab === t.id ? "bg-surface text-foreground shadow-sm" : "text-muted-foreground"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {tab === "today" && (
        <ul className="mt-5 space-y-2">
          {visitors.map((v) => (
            <li key={v.id} className="card-surface flex items-center gap-3 p-4">
              <div className={`grid h-10 w-10 shrink-0 place-items-center rounded-xl ${v.status === "in" ? "bg-success/15 text-success" : "bg-muted text-muted-foreground"}`}>
                {v.purpose === "Package" ? <Package className="h-5 w-5" /> : v.status === "in" ? <LogIn className="h-5 w-5" /> : <LogOut className="h-5 w-5" />}
              </div>
              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-semibold text-foreground">{v.name}</p>
                <p className="text-xs text-muted-foreground">{v.purpose} · Flat {v.flat}</p>
              </div>
              <div className="text-right">
                <p className="text-xs font-medium text-foreground">{v.time}</p>
                <p className={`text-[11px] uppercase tracking-wider ${v.status === "in" ? "text-success" : "text-muted-foreground"}`}>
                  {v.status === "in" ? "Inside" : "Exited"}
                </p>
              </div>
            </li>
          ))}
        </ul>
      )}

      {tab === "expected" && (
        <EmptyState
          title="No expected visitors"
          body="Pre-approve guests so security can let them in with one tap."
        />
      )}
      {tab === "passes" && (
        <ul className="mt-5 space-y-2">
          {[
            { name: "Sunita Devi", role: "Housekeeping", days: "Mon–Sat · 8:00–9:00 AM" },
            { name: "Ramesh", role: "Driver", days: "All days · 7:00 AM–8:00 PM" },
            { name: "Anjali", role: "Cook", days: "Mon–Fri · 6:00–8:00 PM" },
          ].map((p) => (
            <li key={p.name} className="card-surface p-4">
              <p className="text-sm font-semibold text-foreground">{p.name}</p>
              <p className="text-xs text-muted-foreground">{p.role}</p>
              <p className="mt-1 text-xs text-muted-foreground">{p.days}</p>
            </li>
          ))}
        </ul>
      )}
    </AppShell>
  );
}

function EmptyState({ title, body }: { title: string; body: string }) {
  return (
    <div className="mt-8 card-surface px-6 py-10 text-center">
      <p className="font-display text-base font-semibold text-foreground">{title}</p>
      <p className="mt-1 text-sm text-muted-foreground">{body}</p>
    </div>
  );
}
