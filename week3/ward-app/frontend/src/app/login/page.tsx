import { ArrowLeft } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import { Suspense } from "react";

import { LoginForm } from "@/components/LoginForm";
import { homeFor } from "@/lib/routes";
import { getSessionUser } from "@/lib/session";

export const metadata: Metadata = { title: "Sign in" };

const STEPS = [
  ["Input", "CGMacros replay, meal photo, voice, text", "bg-module-input"],
  ["Perception", "sensor calibration, meal response, NLP, vision, speech", "bg-module-perception"],
  ["Attention", "what matters now — and what is noise", "bg-module-attention"],
  ["Memory", "Redis working memory + PostgreSQL long-term memory", "bg-module-memory"],
  ["Knowledge", "knowledge graph and if–then rules", "bg-module-knowledge"],
  ["Output", "coaching, request for data, or clinician review", "bg-module-output"],
];

export default async function LoginPage() {
  const user = await getSessionUser();
  if (user) redirect(homeFor(user.role));
  return (
    <main className="grid min-h-screen lg:grid-cols-[1.1fr_1fr]">
      <section className="hidden flex-col justify-between bg-navy-700 p-12 text-white lg:flex">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-navy-200">Ward</p>
          <h2 className="mt-4 max-w-md text-4xl font-semibold leading-tight">
            A diabetes coach that perceives, attends, remembers and explains.
          </h2>
          <p className="mt-4 max-w-md text-navy-100">
            Replays a real CGMacros recording of a person with type 2 diabetes and turns it into safe, personal lifestyle advice.
          </p>
        </div>
        <ol className="space-y-3">
          {STEPS.map(([name, detail, color], i) => (
            <li key={name} className="flex items-center gap-3">
              <span className={`flex size-7 items-center justify-center rounded-full text-xs font-semibold ${color}`}>{i + 1}</span>
              <span className="font-medium">{name}</span>
              <span className="text-sm text-navy-200">{detail}</span>
            </li>
          ))}
        </ol>
        <p className="text-xs text-navy-200">Research prototype · not a medical device · data: CGMacros (PhysioNet, CC BY-NC-SA 4.0)</p>
      </section>
      <section className="relative flex items-center justify-center p-6">
        <Link href="/" className="absolute left-6 top-6 inline-flex items-center gap-1.5 text-sm text-slate-500 hover:text-slate-900">
          <ArrowLeft className="size-4" aria-hidden />
          About Ward
        </Link>
        <Suspense>
          <LoginForm />
        </Suspense>
      </section>
    </main>
  );
}
