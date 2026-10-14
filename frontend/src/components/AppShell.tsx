"use client";

import clsx from "clsx";
import { Activity, Brain, History, LayoutDashboard, LogOut, Scale, ScrollText, Stethoscope } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState, type ReactNode } from "react";

import { ModelStatus } from "@/components/ModelStatus";
import { Badge, Button } from "@/components/ui";
import { api } from "@/lib/api";
import { homeFor } from "@/lib/routes";
import type { User } from "@/lib/types";

const NAV = {
  patient: [
    { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
    { href: "/history", label: "History", icon: History },
    { href: "/memory", label: "Memory", icon: Brain },
    { href: "/decision", label: "Decision Lab", icon: Scale },
  ],
  clinician: [
    { href: "/clinician", label: "Escalations", icon: Stethoscope },
    { href: "/clinician/audit", label: "Audit trail", icon: ScrollText },
    { href: "/decision", label: "Decision Lab", icon: Scale },
  ],
} as const;

function isActive(pathname: string, href: string, all: readonly { href: string }[]): boolean {
  if (pathname === href) return true;
  if (!pathname.startsWith(`${href}/`)) return false;
  // a more specific nav item wins (e.g. /clinician/audit over /clinician)
  return !all.some((o) => o.href !== href && o.href.startsWith(`${href}/`) && pathname.startsWith(o.href));
}

export function AppShell({ user, children }: { user: User; children: ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [leaving, setLeaving] = useState(false);
  const nav = NAV[user.role];

  async function logout() {
    setLeaving(true);
    try {
      await api.logout();
    } finally {
      router.replace("/login");
      router.refresh();
    }
  }

  return (
    <div className="flex min-h-screen flex-col">
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center gap-6 px-4 py-3 sm:px-6">
          <Link href={homeFor(user.role)} className="flex items-center gap-2">
            <span className="flex size-8 items-center justify-center rounded-xl bg-navy-700 text-white">
              <Activity className="size-4" aria-hidden />
            </span>
            <span className="font-semibold text-slate-900">Ward</span>
          </Link>
          <nav aria-label="Main" className="flex items-center gap-1">
            {nav.map(({ href, label, icon: Icon }) => (
              <Link key={href} href={href}
                className={clsx("flex items-center gap-2 rounded-lg px-3 py-1.5 text-sm font-medium",
                  isActive(pathname, href, nav) ? "bg-navy-50 text-navy-700" : "text-slate-600 hover:bg-slate-100 hover:text-slate-900")}>
                <Icon className="size-4" aria-hidden />
                <span className="hidden sm:inline">{label}</span>
              </Link>
            ))}
          </nav>
          <div className="ml-auto flex items-center gap-3">
            <ModelStatus />
            <div className="hidden text-right md:block">
              <p className="text-sm font-medium text-slate-900">{user.display_name}</p>
              <Badge tone={user.role === "clinician" ? "red" : "blue"}>{user.role}</Badge>
            </div>
            <Button variant="ghost" size="sm" onClick={logout} loading={leaving} icon={<LogOut className="size-4" aria-hidden />}>
              <span className="hidden sm:inline">Sign out</span>
            </Button>
          </div>
        </div>
      </header>
      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6">{children}</main>
      <footer className="border-t border-slate-200 py-4 text-center text-xs text-slate-500">
        Ward research prototype — not a medical device. Data: CGMacros participant 36 (PhysioNet, CC BY-NC-SA 4.0).{" "}
        <Link href="/" className="font-medium text-navy-600 hover:text-navy-700">About this project</Link>
      </footer>
    </div>
  );
}
