import type { Metadata } from "next";

import { EscalationView } from "@/components/clinician/EscalationView";
import { requireRole } from "@/lib/session";

export const metadata: Metadata = { title: "Escalation" };

export default async function EscalationPage({ params }: PageProps<"/clinician/[id]">) {
  await requireRole("clinician");
  const { id } = await params;
  return <EscalationView id={id} />;
}
