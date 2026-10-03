"use client";

import clsx from "clsx";
import { useState } from "react";

import { Badge, EmptyState, ScoreBar } from "@/components/ui";
import { humanize } from "@/lib/format";
import type { Gate, RunPayload } from "@/lib/types";

const GATE_TONE: Record<Gate, "green" | "amber" | "slate"> = { pass: "green", "needs confirmation": "amber", ignored: "slate" };
const PART_COLORS: Record<string, string> = {
  rise: "bg-red-600", peak: "bg-amber-700", time_high: "bg-module-memory", speed: "bg-module-perception",
  personal: "bg-navy-700", sedentary: "bg-module-output",
};

export function AttentionTab({ a }: { a: RunPayload["attention"] }) {
  const [open, setOpen] = useState<number | null>(0);
  if (!a.ranking.length) return <EmptyState title="Nothing to rank">No candidate items were perceived.</EmptyState>;
  return (
    <div className="space-y-5">
      <p className="text-sm text-slate-600">
        Every perceived item gets an importance score. Items scoring at least <strong>0.4</strong> are selected; selected items with
        confidence below <strong>0.6</strong> need confirmation instead of autonomous advice.
      </p>
      <ul className="space-y-2">
        {a.ranking.map((item, i) => (
          <li key={item.item} className="rounded-xl border border-slate-200">
            <button type="button" onClick={() => setOpen(open === i ? null : i)} aria-expanded={open === i}
              className="grid w-full grid-cols-[1fr_auto] items-center gap-x-4 gap-y-1 p-3 text-left sm:grid-cols-[1.4fr_1fr_auto]">
              <span>
                <span className="block text-sm font-medium text-slate-900">{item.item}</span>
                <span className="text-xs text-slate-500">{humanize(item.category)}</span>
              </span>
              <span className="order-3 col-span-2 flex items-center gap-2 sm:order-none sm:col-span-1">
                <ScoreBar value={item.score} color={item.gate === "ignored" ? "bg-slate-400" : "bg-module-attention"} />
                <span className="w-10 text-right font-mono text-xs">{item.score.toFixed(2)}</span>
              </span>
              <Badge tone={GATE_TONE[item.gate]}>{item.gate}</Badge>
            </button>
            {open === i && (
              <ul className="space-y-1 border-t border-slate-100 px-3 py-2 text-xs text-slate-600">
                {item.reasons.map((r) => <li key={r}>• {r}</li>)}
                <li className="text-slate-400">confidence {item.confidence.toFixed(2)}</li>
              </ul>
            )}
          </li>
        ))}
      </ul>
      {a.meal_score && (
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Post-meal score by criterion</p>
          <div className="mt-2 flex h-4 overflow-hidden rounded-full bg-slate-100" role="img" aria-label={`Score ${a.meal_score.score}`}>
            {Object.entries(a.meal_score.parts).map(([k, v]) => (
              <div key={k} className={clsx("h-full", PART_COLORS[k] ?? "bg-slate-400")} style={{ width: `${v * 100}%` }} title={`${humanize(k)} ${v}`} />
            ))}
          </div>
          <ul className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-600">
            {Object.entries(a.meal_score.parts).map(([k, v]) => (
              <li key={k} className="flex items-center gap-1.5"><span className={clsx("size-2 rounded-full", PART_COLORS[k])} />{humanize(k)} {v.toFixed(2)}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
