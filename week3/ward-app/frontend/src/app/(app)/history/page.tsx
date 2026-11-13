import type { Metadata } from "next";

import { HistoryView } from "@/components/dashboard/HistoryView";
import { requireRole } from "@/lib/session";

export const metadata: Metadata = { title: "History" };

export default async function HistoryPage() {
  await requireRole("patient");
  return <HistoryView />;
}
