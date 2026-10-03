import type { Metadata } from "next";

import { EscalationList } from "@/components/clinician/EscalationList";
import { requireRole } from "@/lib/session";

export const metadata: Metadata = { title: "Escalations" };

export default async function ClinicianPage() {
  await requireRole("clinician");
  return <EscalationList />;
}
