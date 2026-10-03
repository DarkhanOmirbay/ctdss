import type { Metadata } from "next";

import { RunView } from "@/components/result/RunView";
import { getSessionUser } from "@/lib/session";
import { redirect } from "next/navigation";

export const metadata: Metadata = { title: "Analysis" };

export default async function RunPage({ params }: PageProps<"/runs/[id]">) {
  if (!(await getSessionUser())) redirect("/login");
  const { id } = await params;
  return <RunView id={id} />;
}
