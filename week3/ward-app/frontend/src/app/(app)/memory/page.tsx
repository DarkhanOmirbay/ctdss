import type { Metadata } from "next";

import { MemoryView } from "@/components/dashboard/MemoryView";
import { requireRole } from "@/lib/session";

export const metadata: Metadata = { title: "Memory" };

export default async function MemoryPage() {
  await requireRole("patient");
  return <MemoryView />;
}
