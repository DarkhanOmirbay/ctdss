import type { Metadata } from "next";

import { Dashboard } from "@/components/dashboard/Dashboard";
import { requireRole } from "@/lib/session";

export const metadata: Metadata = { title: "Dashboard" };

export default async function DashboardPage() {
  await requireRole("patient");
  return <Dashboard />;
}
