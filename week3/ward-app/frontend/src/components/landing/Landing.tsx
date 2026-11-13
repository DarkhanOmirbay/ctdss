import clsx from "clsx";
import { Activity, ArrowDown, ArrowRight, ArrowUpRight, CircleCheck, type LucideIcon, ShieldCheck } from "lucide-react";
import Link from "next/link";
import type { ReactNode } from "react";

import { Badge, buttonClasses } from "@/components/ui";

import {
  A4_CRITERIA, A4_FORMALISATION, A4_MATRIX, A4_PIPELINE, METHODS, MODULES, type Model, NEURAL_MODELS, REQUIREMENTS, SCENARIOS,
  WEIGHTS,
} from "./content";

export interface CallToAction {
  href: string;
  label: string;
}

const SECTIONS = [
  ["how-it-works", "How it works"],
  ["models", "Models"],
  ["assignment", "Assignment 3"],
  ["decision", "Assignment 4"],
  ["demo", "Demo"],
  ["stack", "Stack"],
  ["data", "Data & team"],
] as const;

export function Landing({ cta }: { cta: CallToAction }) {
  return (
    <div className="flex min-h-screen flex-col bg-white">
      <LandingHeader cta={cta} />
      <main className="flex-1">
        <Hero cta={cta} />
        <HowItWorks />
        <Models />
        <Assignment />
        <DecisionSupport />
        <Demo cta={cta} />
        <Stack />
        <DataAndTeam />
      </main>
      <LandingFooter />
    </div>
  );
}

// ----------------------------------------------------------------------------- frame

function LandingHeader({ cta }: { cta: CallToAction }) {
  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center gap-6 px-4 py-3 sm:px-6">
        <Link href="/" className="flex items-center gap-2">
          <span className="flex size-8 items-center justify-center rounded-xl bg-navy-700 text-white">
            <Activity className="size-4" aria-hidden />
          </span>
          <span className="font-semibold text-slate-900">Ward</span>
        </Link>
        <nav aria-label="Sections" className="hidden items-center gap-1 lg:flex">
          {SECTIONS.map(([id, label]) => (
            <a key={id} href={`#${id}`} className="rounded-lg px-3 py-1.5 text-sm text-slate-600 hover:bg-slate-100 hover:text-slate-900">
              {label}
            </a>
          ))}
        </nav>
        <Link href={cta.href} className={buttonClasses("primary", "sm", "ml-auto")}>
          {cta.label}
          <ArrowRight className="size-4" aria-hidden />
        </Link>
      </div>
    </header>
  );
}

function LandingFooter() {
  return (
    <footer className="bg-navy-900 text-navy-200">
      <div className="mx-auto flex max-w-7xl flex-col gap-4 px-4 py-8 text-sm sm:px-6 md:flex-row md:items-center md:justify-between">
        <p>
          <span className="font-medium text-white">Ward</span> — research prototype, not a medical device. It never gives medication or
          insulin advice.
        </p>
        <nav aria-label="Footer" className="flex flex-wrap gap-x-5 gap-y-2">
          <a href="#how-it-works" className="hover:text-white">How it works</a>
          <a href="#assignment" className="hover:text-white">Assignment</a>
          <Link href="/login" className="hover:text-white">Sign in</Link>
        </nav>
      </div>
    </footer>
  );
}

function Section({ id, kicker, title, lead, tone = "white", children }: {
  id: string;
  kicker: string;
  title: string;
  lead?: ReactNode;
  tone?: "white" | "slate";
  children: ReactNode;
}) {
  return (
    <section id={id} aria-labelledby={`${id}-title`} className={clsx("scroll-mt-16 py-16 sm:py-20", tone === "slate" && "bg-slate-50")}>
      <div className="mx-auto max-w-7xl px-4 sm:px-6">
        <p className="text-sm font-semibold uppercase tracking-[0.16em] text-navy-500">{kicker}</p>
        <h2 id={`${id}-title`} className="mt-2 max-w-3xl text-3xl font-semibold tracking-tight text-slate-900 sm:text-4xl">{title}</h2>
        {lead && <p className="mt-4 max-w-3xl text-lg text-slate-600">{lead}</p>}
        <div className="mt-10">{children}</div>
      </div>
    </section>
  );
}

// ----------------------------------------------------------------------------- hero

const STATS = [
  ["12 days", "of real CGM data from two sensors"],
  ["30 meals", "with photos and macronutrients"],
  ["2 models", "for meal photos and voice notes"],
  ["11 rules", "over a 74-concept knowledge graph"],
];

const TRACE = [
  ["Input", "photo and voice note, replay clock 14:36", "bg-module-input"],
  ["Perception", "rise +82 mg/dL; photo: burrito 0.96", "bg-module-perception"],
  ["Attention", "lunch response 0.70, selected", "bg-module-attention"],
  ["Memory", "walking dismissed earlier: “at work”", "bg-module-memory"],
  ["Knowledge", "rules R5, R7, R8, R9, R10 fired", "bg-module-knowledge"],
  ["Output", "swap the starch for a salad bowl", "bg-module-output"],
];

function Hero({ cta }: { cta: CallToAction }) {
  return (
    <section className="relative overflow-hidden bg-navy-900 text-white">
      <div aria-hidden className="pointer-events-none absolute -right-40 -top-40 size-[36rem] rounded-full bg-module-perception/25 blur-3xl" />
      <div className="relative mx-auto grid max-w-7xl gap-12 px-4 py-16 sm:px-6 lg:grid-cols-[1.05fr_1fr] lg:items-center lg:py-24">
        <div>
          <p className="flex flex-wrap items-center gap-x-3 gap-y-2 text-sm text-navy-200">
            <span className="rounded-full bg-white/10 px-3 py-1 font-semibold text-white ring-1 ring-inset ring-white/20">
              Practical Assignments 3 and 4
            </span>
            Cognitive Technologies and Decision Support Systems
          </p>
          <h1 className="mt-4 text-4xl font-semibold leading-tight tracking-tight sm:text-5xl">
            A diabetes coach that perceives, attends, remembers and explains.
          </h1>
          <p className="mt-5 max-w-xl text-lg text-navy-100">
            Ward replays a real continuous glucose recording of a person with type 2 diabetes and turns glucose, activity,
            meal photos, voice notes and text into safe lifestyle advice, with the reasoning behind every decision on screen.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link href={cta.href} className={buttonClasses("secondary", "lg", "border-transparent")}>
              {cta.label}
              <ArrowRight className="size-4" aria-hidden />
            </Link>
            <a href="#assignment"
              className="inline-flex items-center gap-2 rounded-xl px-5 py-3 text-base font-medium text-white ring-1 ring-inset ring-white/30 hover:bg-white/10">
              Assignment requirements
            </a>
          </div>
          <dl className="mt-12 grid max-w-xl grid-cols-2 gap-x-6 gap-y-5 sm:grid-cols-4">
            {STATS.map(([value, label]) => (
              <div key={value}>
                <dt className="sr-only">{label}</dt>
                <dd className="text-2xl font-semibold">{value}</dd>
                <dd className="mt-0.5 text-sm leading-snug text-navy-200">{label}</dd>
              </div>
            ))}
          </dl>
        </div>
        <DecisionPreview />
      </div>
    </section>
  );
}

function DecisionPreview() {
  return (
    <figure className="rounded-2xl bg-white p-5 text-slate-900 shadow-2xl ring-1 ring-black/5 sm:p-6">
      <div className="flex items-center justify-between gap-3">
        <p className="text-sm font-semibold">Ward&apos;s decision</p>
        <Badge tone="green">Coaching</Badge>
      </div>
      <p className="mt-0.5 text-xs text-slate-500">Scenario E3 · repeat high-carb lunch · real output of the app</p>
      <blockquote className="mt-4 rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-[15px] leading-relaxed text-emerald-950">
        “Your glucose rose +82 mg/dL after your burrito lunch (peak 189). Walking after lunch doesn&apos;t suit you right now, so
        next time try a salad bowl instead of the tortilla and white rice: your salad bowl on 5 Apr changed glucose by only -14 mg/dL.”
      </blockquote>
      <ol className="mt-4 grid gap-2 sm:grid-cols-2">
        {TRACE.map(([name, detail, dot], i) => (
          <li key={name} className="flex gap-2.5 rounded-lg bg-slate-50 p-2.5">
            <span className={clsx("flex size-5 shrink-0 items-center justify-center rounded-full text-[11px] font-semibold text-white", dot)}>{i + 1}</span>
            <span>
              <span className="block text-xs font-semibold text-slate-900">{name}</span>
              <span className="block text-xs text-slate-600">{detail}</span>
            </span>
          </li>
        ))}
      </ol>
      <figcaption className="mt-3 text-xs text-slate-500">Every result in the app comes with this six-step trace.</figcaption>
    </figure>
  );
}

// ----------------------------------------------------------------------------- sections

function HowItWorks() {
  return (
    <Section id="how-it-works" kicker="How Ward thinks" title="One cognitive cycle, six modules"
      lead="Every analysis runs the architecture analysed in Assignment 2, end to end: Input → Perception → Attention → Memory → Knowledge representation → Output.">
      <ol className="mb-10 flex flex-wrap items-center gap-2" aria-label="The cycle">
        {MODULES.map((m, i) => (
          <li key={m.name} className="flex items-center gap-2">
            <span className="inline-flex items-center gap-2 rounded-full border border-slate-200 bg-white py-1 pl-1 pr-3 text-sm font-medium text-slate-800 shadow-sm">
              <span className={clsx("flex size-6 items-center justify-center rounded-full text-xs font-semibold text-white", m.dot)}>{i + 1}</span>
              {m.name}
            </span>
            {i < MODULES.length - 1 && <ArrowRight className="size-4 text-slate-400" aria-hidden />}
          </li>
        ))}
      </ol>
      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
        {MODULES.map((m, i) => (
          <article key={m.name} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="flex items-center gap-3">
              <span className={clsx("flex size-8 items-center justify-center rounded-full text-sm font-semibold text-white", m.dot)}>{i + 1}</span>
              <div>
                <h3 className={clsx("text-sm font-semibold uppercase tracking-wide", m.text)}>{m.name}</h3>
                <p className="font-medium text-slate-900">{m.title}</p>
              </div>
            </div>
            <ul className="mt-4 space-y-2 text-sm leading-relaxed text-slate-600">
              {m.points.map((p) => (
                <li key={p} className="flex gap-2">
                  <span className={clsx("mt-2 size-1.5 shrink-0 rounded-full", m.dot)} aria-hidden />
                  <span>{p}</span>
                </li>
              ))}
            </ul>
          </article>
        ))}
      </div>
    </Section>
  );
}

function ModelCard({ model, large = false }: { model: Model; large?: boolean }) {
  return (
    <article className={clsx("flex flex-col rounded-2xl border border-slate-200 bg-white shadow-sm", large ? "p-6" : "p-5")}>
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{model.task}</p>
      <h3 className={clsx("mt-1 font-semibold text-slate-900", large ? "font-mono text-lg" : "text-base")}>
        {model.href ? (
          <a href={model.href} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:text-navy-600">
            {model.name}
            <ArrowUpRight className="size-4" aria-hidden />
            <span className="sr-only">(model card on Hugging Face, opens in a new tab)</span>
          </a>
        ) : model.name}
      </h3>
      <ul className="mt-3 space-y-1.5 text-sm text-slate-600">
        {model.facts.map((f) => <li key={f}>{f}</li>)}
      </ul>
      <p className="mt-4 rounded-xl bg-slate-50 p-3 text-sm leading-relaxed text-slate-700">
        <span className="font-medium text-slate-900">In Ward: </span>{model.use}
      </p>
      {model.meta.length > 0 && (
        <p className="mt-4 flex flex-wrap gap-1.5">
          {model.meta.map((m) => <Badge key={m}>{m}</Badge>)}
        </p>
      )}
    </article>
  );
}

function Models() {
  return (
    <Section id="models" tone="slate" kicker="Models and methods" title="Two pretrained neural models; everything else can be inspected"
      lead="The neural models only read meal photos and voice notes. Decisions come from statistics, rules and a knowledge graph whose every step is visible.">
      <div className="grid gap-5 lg:grid-cols-2">
        {NEURAL_MODELS.map((m) => <ModelCard key={m.name} model={m} large />)}
      </div>
      <div className="mt-5 grid gap-5 md:grid-cols-3">
        {METHODS.map((m) => <ModelCard key={m.name} model={m} />)}
      </div>
      <div className="mt-8 flex gap-4 rounded-2xl border border-navy-100 bg-navy-50 p-5 text-sm leading-relaxed text-navy-900">
        <ShieldCheck className="mt-0.5 size-5 shrink-0 text-navy-600" aria-hidden />
        <p>
          <span className="font-semibold">No large language model writes the advice.</span> Messages are templates filled in by the
          rules, so every sentence traces back to a rule and a measurement. Both models run on CPU inside the API container (about
          0.5 GB of weights, downloaded once from Hugging Face), and no user data is sent to an outside AI service.
        </p>
      </div>
    </Section>
  );
}

function Assignment() {
  return (
    <Section id="assignment" kicker="Practical Assignment 3" title="Implementation of a cognitive prototype of an AI system"
      lead="The brief: build a working prototype that implements and demonstrates four cognitive functions (Perception, Attention, Memory and Knowledge Representation) and link them in one scenario. Below, each requirement of the brief with how Ward meets it.">
      <div className="grid gap-5 lg:grid-cols-[1fr_1.4fr]">
        <div className="rounded-2xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-900">Format and submission</h3>
          <dl className="mt-3 space-y-3 text-sm">
            <div>
              <dt className="text-slate-500">Format</dt>
              <dd className="text-slate-800">Group assignment, same group as Assignment 2</dd>
            </div>
            <div>
              <dt className="text-slate-500">Submit</dt>
              <dd className="text-slate-800">Source code (Jupyter notebook or Python project), a brief technical report in PDF, and a 5–7 slide presentation</dd>
            </div>
            <div>
              <dt className="text-slate-500">Defence</dt>
              <dd className="text-slate-800">10–12 minutes, sharing the screen to launch the project and show the slides</dd>
            </div>
          </dl>
        </div>
        <div className="rounded-2xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-900">How it is graded</h3>
          <div className="mt-4 flex h-3 gap-0.5 overflow-hidden rounded-full" aria-hidden>
            {WEIGHTS.map((w) => <span key={w.label} className={w.bar} style={{ flexGrow: w.weight }} />)}
          </div>
          <ul className="mt-4 grid gap-x-6 gap-y-2 text-sm sm:grid-cols-2">
            {WEIGHTS.map((w) => (
              <li key={w.label} className="flex items-start gap-2">
                <span className={clsx("mt-1.5 size-2.5 shrink-0 rounded-sm", w.bar)} aria-hidden />
                <span className="text-slate-700"><span className="font-semibold text-slate-900">{w.weight} %</span> {w.label}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="mt-8 space-y-5">
        {REQUIREMENTS.map((g) => (
          <article key={g.module} className="overflow-hidden rounded-2xl border border-slate-200">
            <header className="flex flex-wrap items-center gap-3 border-b border-slate-200 bg-slate-50 px-6 py-3">
              <span className={clsx("size-3 rounded-full", g.dot)} aria-hidden />
              <h3 className="font-semibold text-slate-900">{g.module}</h3>
              <span className="text-sm text-slate-500">{g.weight} of the grade</span>
            </header>
            <ul className="divide-y divide-slate-100">
              {g.items.map((r) => (
                <li key={r.brief} className="grid gap-1 px-6 py-4 md:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] md:gap-8">
                  <p className="flex gap-2 text-sm font-medium text-slate-900">
                    <CircleCheck className="mt-0.5 size-4 shrink-0 text-module-output" aria-label="met" />
                    {r.brief}
                  </p>
                  <p className="pl-6 text-sm leading-relaxed text-slate-600 md:pl-0">
                    {r.how}
                    {r.where && (
                      <>
                        {" "}
                        <Link href={r.where.href} className="inline-flex items-center gap-0.5 font-medium text-navy-600 hover:text-navy-700">
                          {r.where.label}
                          <ArrowRight className="size-3.5" aria-hidden />
                        </Link>
                      </>
                    )}
                  </p>
                </li>
              ))}
            </ul>
          </article>
        ))}
      </div>
    </Section>
  );
}

function DecisionSupport() {
  const benefit = (t: string) => (t === "benefit" ? "↑ benefit" : "↓ cost");
  return (
    <Section id="decision" kicker="Practical Assignment 4" title="A multi-criteria DSS: which routine action fits best?"
      lead="Once Ward has decided that coaching is appropriate, several actions could help. The Decision Lab ranks them with two methods, the Weighted Sum Model and TOPSIS, and Ward's own analysis sets which actions are even allowed.">
      <div className="grid gap-5 lg:grid-cols-[1fr_1.3fr]">
        <div className="rounded-2xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-900">Task 4.1 · The decision, formalised</h3>
          <dl className="mt-3 space-y-3 text-sm">
            {A4_FORMALISATION.map(([k, v]) => (
              <div key={k}>
                <dt className="text-slate-500">{k}</dt>
                <dd className="text-slate-800">{v}</dd>
              </div>
            ))}
          </dl>
        </div>
        <div className="overflow-x-auto rounded-2xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-900">Decision matrix and weights</h3>
          <table className="mt-3 w-full text-sm">
            <thead className="text-left text-xs text-slate-500">
              <tr>
                <th className="py-2 pr-2 font-medium">Alternative</th>
                {A4_CRITERIA.map((c) => (
                  <th key={c.label} className="px-1 py-2 text-right font-medium">
                    <span className="block text-slate-700">{c.label}</span>
                    {benefit(c.type)} · {c.unit}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 tabular-nums">
              {A4_MATRIX.map((a) => (
                <tr key={a.id}>
                  <td className="py-2 pr-2">
                    <span className="font-medium text-slate-900">{a.id} · {a.label}</span>
                    <span className="block text-xs text-slate-500">{a.consequence}</span>
                  </td>
                  {a.values.map((v, i) => <td key={i} className="px-1 py-2 text-right">{v}</td>)}
                </tr>
              ))}
              <tr className="font-semibold text-slate-900">
                <td className="py-2 pr-2">Weight (sum = 1)</td>
                {A4_CRITERIA.map((c) => <td key={c.label} className="px-1 py-2 text-right">{c.weight.toFixed(2)}</td>)}
              </tr>
            </tbody>
          </table>
          <p className="mt-3 text-xs text-slate-500">Ratings are illustrative teaching values, not measured health effects.</p>
        </div>
      </div>

      <article className="mt-8 overflow-hidden rounded-2xl border border-slate-200">
        <header className="flex flex-wrap items-center gap-3 border-b border-slate-200 bg-slate-50 px-6 py-3">
          <span className="size-3 rounded-full bg-module-knowledge" aria-hidden />
          <h3 className="font-semibold text-slate-900">Task 4.2 · Input → Normalisation → WSM → TOPSIS → Ranking → Visualisation</h3>
        </header>
        <ul className="divide-y divide-slate-100">
          {A4_PIPELINE.map((r) => (
            <li key={r.brief} className="grid gap-1 px-6 py-4 md:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] md:gap-8">
              <p className="flex gap-2 text-sm font-medium text-slate-900">
                <CircleCheck className="mt-0.5 size-4 shrink-0 text-module-output" aria-label="met" />
                {r.brief}
              </p>
              <p className="pl-6 text-sm leading-relaxed text-slate-600 md:pl-0">
                {r.how}
                {r.where && (
                  <>
                    {" "}
                    <Link href={r.where.href} className="inline-flex items-center gap-0.5 font-medium text-navy-600 hover:text-navy-700">
                      {r.where.label}
                      <ArrowRight className="size-3.5" aria-hidden />
                    </Link>
                  </>
                )}
              </p>
            </li>
          ))}
        </ul>
      </article>

      <div className="mt-8 grid gap-5 lg:grid-cols-[1.2fr_1fr]">
        <div className="overflow-x-auto rounded-2xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-900">Baseline result: the methods disagree</h3>
          <table className="mt-3 w-full text-sm">
            <thead className="text-left text-xs text-slate-500">
              <tr>
                <th className="py-2 font-medium">Alternative</th>
                <th className="py-2 text-right font-medium">WSM score</th>
                <th className="py-2 text-right font-medium">WSM rank</th>
                <th className="py-2 text-right font-medium">TOPSIS score</th>
                <th className="py-2 text-right font-medium">TOPSIS rank</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 tabular-nums">
              {A4_MATRIX.map((a) => (
                <tr key={a.id}>
                  <td className="py-2 font-medium text-slate-900">{a.id} · {a.label}</td>
                  <td className="py-2 text-right">{a.wsm.toFixed(3)}</td>
                  <td className={clsx("py-2 text-right", a.wsmRank === 1 && "font-semibold text-module-output")}>{a.wsmRank}</td>
                  <td className="py-2 text-right">{a.topsis.toFixed(3)}</td>
                  <td className={clsx("py-2 text-right", a.topsisRank === 1 && "font-semibold text-module-output")}>{a.topsisRank}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="space-y-4 rounded-2xl border border-slate-200 p-6 text-sm leading-relaxed text-slate-700">
          <p><span className="font-semibold text-slate-900">Same winner? No.</span> WSM picks the alternative meal (A2); TOPSIS picks water instead of a sugary drink (A5).</p>
          <p><span className="font-semibold text-slate-900">Why?</span> WSM stretches each criterion to its observed range, so A2&apos;s top preference and support count fully. TOPSIS keeps the relative spread and measures distance to the ideal option, and A5&apos;s minimal time and effort put it closest.</p>
          <p><span className="font-semibold text-slate-900">Sensitivity.</span> Time-focused weights make both methods pick A5; relevance-focused weights make both pick the walk (A1).</p>
          <p><span className="font-semibold text-slate-900">Link to Ward.</span> A situation can come from Ward&apos;s latest analysis. After E3, the stored “at work” barrier removes the walk and the missing drink removes A5. After E4, the safety alert blocks the ranking entirely.</p>
          <Link href="/decision" className={buttonClasses("primary", "md")}>
            Open the Decision Lab
            <ArrowRight className="size-4" aria-hidden />
          </Link>
        </div>
      </div>
    </Section>
  );
}

function Demo({ cta }: { cta: CallToAction }) {
  return (
    <Section id="demo" tone="slate" kicker="Try it" title="Five situations from the recording"
      lead="Each one runs the full cycle and shows the six items the brief asks for: input, perception, attention, memory, knowledge and the result. Run E1, dismiss the walk with a reason, then run E3 and the advice changes.">
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        {SCENARIOS.map((s) => (
          <article key={s.id} className="flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <Badge tone={s.tone} className="self-start">{s.id}</Badge>
            <h3 className="mt-3 font-medium leading-snug text-slate-900">{s.title}</h3>
            <p className="mt-2 text-sm text-slate-500">{s.input}</p>
            <p className="mt-auto pt-4 text-sm leading-relaxed text-slate-700">
              <span className="font-medium text-slate-900">Ward: </span>{s.result}
            </p>
          </article>
        ))}
      </div>
      <Link href={cta.href} className={buttonClasses("primary", "lg", "mt-8")}>
        {cta.label}
        <ArrowRight className="size-4" aria-hidden />
      </Link>
    </Section>
  );
}

function Box({ title, detail, highlight = false }: { title: string; detail: string; highlight?: boolean }) {
  return (
    <div className={clsx("rounded-xl border p-4 shadow-sm", highlight ? "border-navy-200 bg-navy-50" : "border-slate-200 bg-white")}>
      <p className="font-semibold text-slate-900">{title}</p>
      <p className="mt-1 text-sm text-slate-600">{detail}</p>
    </div>
  );
}

function Arrow({ icon: Icon = ArrowRight }: { icon?: LucideIcon }) {
  return (
    <div className="flex items-center justify-center text-slate-400" aria-hidden>
      <ArrowDown className="size-5 lg:hidden" />
      <Icon className="hidden size-5 lg:block" />
    </div>
  );
}

const SECURITY = [
  "Passwords hashed with bcrypt; the session is an httpOnly, SameSite JWT cookie",
  "Patient and clinician roles enforced on every API endpoint",
  "Failed sign-ins throttled per account and per client; audit log of logins, analyses, feedback, PDF downloads and erasures",
  "Uploads checked and decoded: photos re-encoded without EXIF or GPS data, voice converted with ffmpeg",
  "One origin for the browser (no CORS), security headers and a Content Security Policy",
];

function Stack() {
  return (
    <Section id="stack" kicker="Under the hood" title="A full-stack web app, not just a notebook"
      lead="Four services started with one Docker Compose command. The same engine also runs on its own in the Jupyter notebook and the command-line demo.">
      <div className="grid items-stretch gap-3 lg:grid-cols-[1fr_auto_1.2fr_auto_1.2fr_auto_1.4fr]">
        <Box title="Browser" detail="Patient dashboard, memory view, clinician review" />
        <Arrow />
        <Box title="web · Next.js 16" detail="React 19, TypeScript, Tailwind CSS 4; proxies /api" />
        <Arrow />
        <Box title="api · FastAPI" detail="Auth, uploads, runs, escalations; SQLAlchemy and Alembic" />
        <Arrow />
        <Box title="Ward engine" detail="pandas, scikit-learn, NetworkX, PyTorch and Transformers" highlight />
      </div>
      <p className="mt-5 text-sm text-slate-500">The API keeps its state in two stores:</p>
      <div className="mt-2 grid gap-3 lg:grid-cols-2">
        <Box title="PostgreSQL 16" detail="Long-term memory, users, analyses, escalations, audit log" />
        <Box title="Valkey 8 (Redis)" detail="Working memory with a 3-hour expiry, sign-in throttling" />
      </div>
      <div className="mt-8 rounded-2xl border border-slate-200 p-6">
        <h3 className="flex items-center gap-2 font-semibold text-slate-900">
          <ShieldCheck className="size-5 text-module-output" aria-hidden />
          Security and privacy
        </h3>
        <ul className="mt-3 grid gap-x-8 gap-y-2 text-sm text-slate-600 md:grid-cols-2">
          {SECURITY.map((s) => (
            <li key={s} className="flex gap-2">
              <CircleCheck className="mt-0.5 size-4 shrink-0 text-module-output" aria-hidden />
              {s}
            </li>
          ))}
        </ul>
      </div>
    </Section>
  );
}

function DataAndTeam() {
  return (
    <Section id="data" tone="slate" kicker="Data and team" title="Real data, open models, one team">
      <div className="grid gap-5 lg:grid-cols-[1.6fr_1fr]">
        <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="font-semibold text-slate-900">CGMacros dataset</h3>
          <p className="mt-2 text-sm leading-relaxed text-slate-600">
            Das, A., Kerr, D., Glantz, N., Bevier, W., Santiago, R., Gutierrez-Osuna, R., &amp; Mortazavi, B. J. (2025). CGMacros:
            A pilot scientific dataset for personalized nutrition and diet monitoring. <em>Scientific Data, 12</em>, 1557. Data
            set: Gutierrez-Osuna, R., Kerr, D., Mortazavi, B., &amp; Das, A. (2025). PhysioNet.{" "}
            <a href="https://doi.org/10.13026/3z8q-x658" target="_blank" rel="noreferrer" className="font-medium text-navy-600 hover:text-navy-700">
              doi.org/10.13026/3z8q-x658
            </a>
          </p>
          <ul className="mt-4 space-y-1.5 text-sm text-slate-600">
            <li>Licence CC BY-NC-SA 4.0: non-commercial use, attribution, share-alike.</li>
            <li>Only participant 36 is used (61-year-old man, type 2 diabetes, HbA1c 6.9 %); dates are shifted by the dataset authors.</li>
            <li>Typed text, the synthesised voice note, sleep hours and feedback in the five situations are demo inputs.</li>
          </ul>
        </article>
        <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="font-semibold text-slate-900">Team</h3>
          <ul className="mt-3 space-y-1 text-slate-800">
            <li>Darkhan Omirbay</li>
            <li>Yerzen Arman</li>
            <li>Beknur Yerzhanov</li>
          </ul>
          <p className="mt-4 text-sm leading-relaxed text-slate-600">
            Cognitive Technologies and Decision Support Systems. Assignment 2 analysed Ward&apos;s cognitive architecture;
            Assignment 3 implements it.
          </p>
        </article>
      </div>
    </Section>
  );
}
