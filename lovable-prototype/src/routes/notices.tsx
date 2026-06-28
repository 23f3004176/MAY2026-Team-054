import { createFileRoute } from "@tanstack/react-router";
import { AppShell } from "@/components/app-shell";
import { notices } from "@/lib/mock-data";
import { Pin } from "lucide-react";

export const Route = createFileRoute("/notices")({
  head: () => ({
    meta: [
      { title: "Notices — Sahkar" },
      { name: "description", content: "Society-wide announcements and updates." },
    ],
  }),
  component: NoticesPage,
});

function NoticesPage() {
  return (
    <AppShell title="Notices" subtitle="Shoutbox · Announcements">
      <div className="mt-2 space-y-3">
        {notices.map((n) => (
          <article key={n.id} className="card-surface p-4">
            <div className="flex items-center justify-between gap-2">
              <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
                {n.author} · {n.date}
              </p>
              {n.pinned && (
                <span className="inline-flex items-center gap-1 rounded-full bg-accent/15 px-2 py-0.5 text-[11px] font-semibold text-accent">
                  <Pin className="h-3 w-3" /> Pinned
                </span>
              )}
            </div>
            <h3 className="mt-2 font-display text-lg font-semibold text-foreground">{n.title}</h3>
            <p className="mt-1 text-sm leading-relaxed text-muted-foreground">{n.body}</p>
          </article>
        ))}
      </div>
    </AppShell>
  );
}
