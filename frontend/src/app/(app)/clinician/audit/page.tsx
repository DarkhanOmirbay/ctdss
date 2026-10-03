import type { Metadata } from "next";

import { AuditTable } from "@/components/clinician/AuditTable";
import { requireRole } from "@/lib/session";

export const metadata: Metadata = { title: "Audit trail" };

export default async function AuditPage() {
  await requireRole("clinician");
  return <AuditTable />;
}
