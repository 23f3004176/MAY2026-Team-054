import { createFileRoute } from "@tanstack/react-router";
import { AppShell } from "@/components/app-shell";
import { moreModules, society } from "@/lib/mock-data";
import { ChevronRight, LogOut, User } from "lucide-react";

export const Route = createFileRoute("/more")({
  head: () => ({
    meta: [
      { title: "More — Sahkar" },
      { name: "description", content: "All society modules — community, finance, operations, engagement, AI." },
    ],
  }),
  component: MorePage,
});

function MorePage() {
  return (
    <AppShell title="More" subtitle="All modules">
      <section className="mt-2 card-surface flex items-center gap-3 p-4">
        <div className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-primary text-primary-foreground">
          <User className="h-6 w-6" />
        </div>
        <div className="min-w-0 flex-1">
          <p className="truncate font-semibold text-foreground">{society.resident}</p>
          <p className="text-xs text-muted-foreground">{society.name} · Flat {society.flat}</p>
        </div>
        <button aria-label="Sign out" className="grid h-10 w-10 place-items-center rounded-xl border border-border text-muted-foreground transition hover:bg-secondary">
          <LogOut className="h-4 w-4" />
        </button>
      </section>

      {moreModules.map((group) => (
        <section key={group.group} className="mt-6">
          <h2 className="px-1 text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
            {group.group}
          </h2>
          <ul className="mt-3 card-surface divide-y divide-border overflow-hidden">
            {group.items.map((item) => (
              <li key={item.label}>
                <button className="flex w-full items-center gap-3 px-4 py-3.5 text-left transition hover:bg-secondary">
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-medium text-foreground">{item.label}</p>
                    <p className="truncate text-xs text-muted-foreground">{item.desc}</p>
                  </div>
                  <ChevronRight className="h-4 w-4 shrink-0 text-muted-foreground" />
                </button>
              </li>
            ))}
          </ul>
        </section>
      ))}

      <p className="mt-8 text-center text-[11px] text-muted-foreground">
        Sahkar prototype · React + Tailwind reference UI
      </p>
    </AppShell>
  );
}
