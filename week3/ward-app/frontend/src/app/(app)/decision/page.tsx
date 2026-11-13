import type { Metadata } from "next";
import { redirect } from "next/navigation";

import { DecisionLab } from "@/components/decision/DecisionLab";
import { getSessionUser } from "@/lib/session";

export const metadata: Metadata = { title: "Decision Lab" };

export default async function DecisionPage() {
  const user = await getSessionUser();
  if (!user) redirect("/login");
  return <DecisionLab role={user.role} />;
}
