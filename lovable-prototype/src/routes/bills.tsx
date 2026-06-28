import { createFileRoute } from "@tanstack/react-router";
import { AppShell } from "@/components/app-shell";
import { bills } from "@/lib/mock-data";
import { QrCode, Download, CheckCircle2, Clock } from "lucide-react";

export const Route = createFileRoute("/bills")({
  head: () => ({
    meta: [
      { title: "Bills & Payments — Sahkar" },
      { name: "description", content: "Pay maintenance bills, scan QR, and view digital receipts." },
    ],
  }),
  component: BillsPage,
});

const inr = (n: number) =>
  new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(n);

function BillsPage() {
  const due = bills.filter((b) => b.status === "due");
  const paid = bills.filter((b) => b.status === "paid");
  const totalDue = due.reduce((s, b) => s + b.amount, 0);

  return (
    <AppShell title="Bills & Payments" subtitle="Maintenance · Funds · Receipts">
      <section className="mt-2 card-surface p-5">
        <p className="text-xs font-medium uppercase tracking-[0.18em] text-muted-foreground">Total outstanding</p>
        <p className="mt-2 font-display text-3xl font-semibold text-foreground">{inr(totalDue)}</p>
        <div className="mt-4 grid grid-cols-2 gap-2">
          <button className="rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground transition hover:brightness-110">
            Pay online
          </button>
          <button className="flex items-center justify-center gap-2 rounded-xl border border-border bg-surface px-4 py-3 text-sm font-semibold text-foreground transition hover:bg-secondary">
            <QrCode className="h-4 w-4" /> Scan QR
          </button>
        </div>
      </section>

      {due.length > 0 && (
        <section className="mt-6">
          <h2 className="font-display text-lg font-semibold">Due</h2>
          <ul className="mt-3 space-y-2">
            {due.map((b) => (
              <BillRow key={b.id} bill={b} />
            ))}
          </ul>
        </section>
      )}

      <section className="mt-6">
        <h2 className="font-display text-lg font-semibold">Paid recently</h2>
        <ul className="mt-3 space-y-2">
          {paid.map((b) => (
            <BillRow key={b.id} bill={b} />
          ))}
        </ul>
      </section>
    </AppShell>
  );
}

function BillRow({ bill }: { bill: (typeof bills)[number] }) {
  const isDue = bill.status === "due";
  return (
    <li className="card-surface flex items-center gap-3 p-4">
      <div className={`grid h-10 w-10 shrink-0 place-items-center rounded-xl ${isDue ? "bg-warning/20 text-warning-foreground" : "bg-success/15 text-success"}`}>
        {isDue ? <Clock className="h-5 w-5" /> : <CheckCircle2 className="h-5 w-5" />}
      </div>
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-semibold text-foreground">{bill.label}</p>
        <p className="text-xs text-muted-foreground">{bill.id} · {isDue ? `Due ${bill.due}` : `Paid · ${bill.due}`}</p>
      </div>
      <div className="text-right">
        <p className="text-sm font-semibold text-foreground">{inr(bill.amount)}</p>
        {!isDue && (
          <button aria-label="Download receipt" className="mt-1 inline-flex items-center gap-1 text-xs text-primary">
            <Download className="h-3 w-3" /> Receipt
          </button>
        )}
      </div>
    </li>
  );
}
