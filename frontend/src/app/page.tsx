import type { Metadata } from "next";

import { Landing } from "@/components/landing/Landing";
import { homeFor } from "@/lib/routes";
import { getSessionUser } from "@/lib/session";

export const metadata: Metadata = {
  title: { absolute: "Ward — a cognitive prototype for type 2 diabetes coaching" },
  description:
    "Ward perceives, attends, remembers and explains: CGM replay, a ViT food classifier, Whisper speech recognition, " +
    "Redis and PostgreSQL memory, and a knowledge graph with if–then rules. Practical Assignment 3.",
};

/** Public landing page; signed-in visitors get a link straight back into the app. */
export default async function LandingPage() {
  const user = await getSessionUser();
  const cta = user
    ? { href: homeFor(user.role), label: user.role === "clinician" ? "Open escalations" : "Open your dashboard" }
    : { href: "/login", label: "Try the live demo" };
  return <Landing cta={cta} />;
}
