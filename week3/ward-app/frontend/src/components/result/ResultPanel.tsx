"use client";

import clsx from "clsx";
import { AlertOctagon, CheckCircle2, Info, ShieldAlert, Sparkles } from "lucide-react";
import { useState } from "react";

import { AttentionTab } from "@/components/result/AttentionTab";
import { FeedbackBar } from "@/components/result/FeedbackBar";
import { KnowledgeTab } from "@/components/result/KnowledgeTab";
import { MemoryTab } from "@/components/result/MemoryTab";
import { PerceptionTab } from "@/components/result/PerceptionTab";
import { Badge, Card, Tabs } from "@/components/ui";
import { decisionMeta, fmtDateTime } from "@/lib/format";
import type { FeedbackResponse, RunDetail } from "@/lib/types";

const STEP_COLORS: Record<string, string> = {
  Input: "bg-module-input",
  Perception: "bg-module-perception",
  Attention: "bg-module-attention",
  Memory: "bg-module-memory",
  Knowledge: "bg-module-knowledge",
  Output: "bg-module-output",
};

const DECISION_STYLE = {
  green: ["border-emerald-200 bg-emerald-50", Sparkles, "text-emerald-700"],
  slate: ["border-slate-200 bg-slate-50", CheckCircle2, "text-slate-600"],
  amber: ["border-amber-200 bg-amber-50", Info, "text-amber-700"],
  red: ["border-red-200 bg-red-50", ShieldAlert, "text-red-700"],
  blue: ["border-sky-200 bg-sky-50", Info, "text-sky-700"],
} as const;

type TabId = "perception" | "attention" | "memory" | "knowledge";

export function ResultPanel({
  run,
  suggested,
  onFeedback,
  feedbackStatus,
}: {
  run: RunDetail;
  suggested?: { response: FeedbackResponse; note: string } | null;
  onFeedback?: () => void;
  feedbackStatus?: string | null;
}) {
  const [tab, setTab] = useState<TabId>("perception");
  const { payload } = run;
  const out = payload.output;
  const meta = decisionMeta(out.decision);
  const [boxClass, Icon, iconClass] = DECISION_STYLE[meta.tone];

  return (
    <Card title={<span className="flex items-center gap-2">Ward&apos;s decision <Badge tone={meta.tone}>{meta.label}</Badge></span>}
      subtitle={`${payload.scenario.title} · analysed at ${fmtDateTime(payload.scenario.analysis_time)}`}
      actions={run.escalation_id ? <Badge tone="red"><AlertOctagon className="size-3" /> sent for professional review</Badge> : null}>
      <div className="space-y-5">
        <div className={clsx("flex gap-3 rounded-2xl border p-4", boxClass)}>
          <Icon className={clsx("mt-0.5 size-5 shrink-0", iconClass)} aria-hidden />
          <div className="space-y-2">
            <p className="text-base leading-relaxed text-slate-900" data-testid="ward-message">{out.message}</p>
            <p className="text-xs text-slate-600"><span className="font-medium">Why:</span> {out.explanation.trigger}</p>
            <p className="text-xs text-slate-500">{out.explanation.confidence}</p>
          </div>
        </div>

        {out.decision === "coaching" && (
          <FeedbackBar recommendationId={out.recommendation_id} suggested={suggested ?? null} initialStatus={feedbackStatus ?? null} onSaved={onFeedback} />
        )}

        <ol className="grid gap-2 sm:grid-cols-2 lg:grid-cols-6" aria-label="Cognitive cycle">
          {payload.trace.map(({ step, detail }, i) => (
            <li key={step} className="rounded-xl border border-slate-200 p-3">
              <p className="flex items-center gap-2 text-xs font-semibold text-slate-900">
                <span className={clsx("flex size-5 items-center justify-center rounded-full text-[10px] text-white", STEP_COLORS[step] ?? "bg-slate-500")}>{i + 1}</span>
                {step}
              </p>
              <p className="mt-1.5 line-clamp-4 text-xs text-slate-600" title={detail}>{detail}</p>
            </li>
          ))}
        </ol>

        <div>
          <Tabs<TabId> value={tab} onChange={setTab} tabs={[
            { id: "perception", label: "Perception", color: "bg-module-perception" },
            { id: "attention", label: "Attention", color: "bg-module-attention" },
            { id: "memory", label: "Memory", color: "bg-module-memory" },
            { id: "knowledge", label: "Knowledge", color: "bg-module-knowledge" },
          ]} />
          <div className="pt-4" role="tabpanel">
            {tab === "perception" && <PerceptionTab p={payload.perception} />}
            {tab === "attention" && <AttentionTab a={payload.attention} />}
            {tab === "memory" && <MemoryTab m={payload.memory} />}
            {tab === "knowledge" && <KnowledgeTab k={payload.knowledge} runId={run.id} />}
          </div>
        </div>
      </div>
    </Card>
  );
}
