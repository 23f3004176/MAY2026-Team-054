import { Link, useRouterState } from "@tanstack/react-router";
import {
  Home,
  Receipt,
  ShieldCheck,
  MessageSquareWarning,
  Megaphone,
  MoreHorizontal,
  Bell,
  type LucideIcon,
} from "lucide-react";
import type { ReactNode } from "react";

type NavItem = { to: string; label: string; icon: LucideIcon };

const NAV: NavItem[] = [
  { to: "/", label: "Home", icon: Home },
  { to: "/bills", label: "Bills", icon: Receipt },
  { to: "/visitors", label: "Visitors", icon: ShieldCheck },
  { to: "/complaints", label: "Issues", icon: MessageSquareWarning },
  { to: "/notices", label: "Notices", icon: Megaphone },
  { to: "/more", label: "More", icon: MoreHorizontal },
];

interface AppShellProps {
  title: string;
  subtitle?: string;
  children: ReactNode;
  hideHeader?: boolean;
}

export function AppShell({ title, subtitle, children, hideHeader }: AppShellProps) {
  const pathname = useRouterState({ select: (s) => s.location.pathname });

  return (
    <div className="min-h-screen bg-background pb-24">
      <div className="mx-auto max-w-md">
        {!hideHeader && (
          <header className="sticky top-0 z-20 bg-background/85 px-5 pt-6 pb-4 backdrop-blur">
            <div className="flex items-start justify-between gap-3">
              <div className="min-w-0">
                {subtitle && (
                  <p className="text-xs font-medium uppercase tracking-[0.18em] text-muted-foreground">
                    {subtitle}
                  </p>
                )}
                <h1 className="mt-1 truncate font-display text-2xl font-semibold text-foreground">
                  {title}
                </h1>
              </div>
              <button
                aria-label="Notifications"
                className="relative grid h-11 w-11 shrink-0 place-items-center rounded-full border border-border bg-surface text-foreground transition hover:bg-secondary"
              >
                <Bell className="h-5 w-5" />
                <span className="absolute right-2.5 top-2.5 h-2 w-2 rounded-full bg-accent" />
              </button>
            </div>
          </header>
        )}

        <main className="px-5">{children}</main>
      </div>

      <nav className="fixed inset-x-0 bottom-0 z-30 border-t border-border bg-surface/95 pb-[env(safe-area-inset-bottom)] backdrop-blur">
        <div className="mx-auto flex max-w-md items-stretch justify-between px-2 py-2">
          {NAV.map((item) => {
            const Icon = item.icon;
            const active =
              item.to === "/"
                ? pathname === "/"
                : pathname.startsWith(item.to);
            return (
              <Link
                key={item.to}
                to={item.to}
                className={`flex flex-1 flex-col items-center gap-1 rounded-xl py-1.5 text-[11px] font-medium transition ${
                  active
                    ? "text-primary"
                    : "text-muted-foreground hover:text-foreground"
                }`}
              >
                <span
                  className={`grid h-9 w-9 place-items-center rounded-xl transition ${
                    active ? "bg-primary/10" : ""
                  }`}
                >
                  <Icon className="h-[18px] w-[18px]" />
                </span>
                {item.label}
              </Link>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
