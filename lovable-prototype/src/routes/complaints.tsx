import { createFileRoute } from "@tanstack/react-router";
import { AppShell } from "@/components/app-shell";
import { complaints } from "@/lib/mock-data";
import { Plus } from "lucide-react";

export const Route = createFileRoute("/complaints")({
  head: () => ({
    meta: [
      { title: "Complaints — Sahkar" },
      { name: "description", content: "Raise and track society complaints." },
    ],
  }),
  component: ComplaintsPage,
});

const STATUS_META: Record<
  (typeof complaints)[number]["status"],
  { label: string; classes: string }
> = {
  pending: { label: "Pending", classes: "bg-accent/15 text-accent" },
  in_progress: { label: "In progress", classes: "bg-warning/25 text-warning-foreground" },
  resolved: { label: "Resolved", classes: "bg-success/15 text-success" },
};

function ComplaintsPage() {
  return (
    <AppShell title="Complaints" subtitle="Raise · Track · Resolve">
      <button className="mt-2 flex w-full items-center justify-center gap-2 rounded-2xl bg-primary px-4 py-3.5 text-sm font-semibold text-primary-foreground transition hover:brightness-110">
        <Plus className="h-4 w-4" /> Raise a new complaint
      </button>

      <div className="mt-6 space-y-2">
        {complaints.map((c) => {
          const meta = STATUS_META[c.status];
          return (
            <article key={c.id} className="card-surface p-4">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <p className="text-sm font-semibold text-foreground">{c.title}</p>
                  <p className="mt-1 text-xs text-muted-foreground">{c.id} · {c.category} · {c.raisedAt}</p>
                </div>
                <span className={`shrink-0 rounded-full px-2.5 py-1 text-[11px] font-semibold ${meta.classes}`}>
                  {meta.label}
                </span>
              </div>
            </article>
          );
        })}
      </div>
    </AppShell>
  );
}
