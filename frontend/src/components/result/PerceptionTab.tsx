import Image from "next/image";

import { Badge, Stat } from "@/components/ui";
import { photoUrl } from "@/lib/api";
import { fmtTime, humanize, mg, pct, signed } from "@/lib/format";
import type { RunPayload } from "@/lib/types";

export function PerceptionTab({ p }: { p: RunPayload["perception"] }) {
  const meal = p.meal;
  const r = meal?.response;
  return (
    <div className="space-y-5">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Stat label="Glucose now" value={<>{mg(p.glucose.current)} <span className="text-base">{p.glucose.trend}</span></>}
          hint={p.glucose.roc != null ? `${p.glucose.roc} mg/dL per min` : undefined} />
        <Stat label="Data quality" value={p.quality.score.toFixed(2)}
          hint={`completeness ${pct(p.quality.completeness)} · agreement ${pct(p.quality.agreement)}`} />
        {r?.complete ? (
          <>
            <Stat label="Post-meal rise" value={`${signed(r.delta)} mg/dL`} hint={`peak ${mg(r.peak)} after ${r.time_to_peak_min} min`} />
            <Stat label="Activity after meal" value={humanize(meal!.activity.level)} hint={`${meal!.activity.mean_mets ?? "—"} METs on average`} />
          </>
        ) : (
          <Stat label="Activity" value={humanize(p.activity.level)} hint={`${p.activity.mean_mets ?? "—"} METs`} />
        )}
      </div>

      {p.quality.flags.length > 0 && (
        <ul className="flex flex-wrap gap-2">
          {p.quality.flags.map((f) => <li key={f}><Badge tone="amber">{f}</Badge></li>)}
        </ul>
      )}

      {meal && (
        <div className="grid gap-4 lg:grid-cols-[1fr_1.2fr]">
          <div className="space-y-2">
            <h3 className="text-sm font-semibold text-slate-900">Meal: {humanize(meal.meal_type)} at {fmtTime(meal.time)}</h3>
            <p className="text-sm text-slate-600">
              {meal.calories ?? "?"} kcal · {meal.carbs ?? "?"} g carbs · {meal.protein ?? "?"} g protein · {meal.fiber ?? "?"} g fibre
            </p>
            {meal.issues.length > 0 && <p className="text-xs text-amber-700">Log check: {meal.issues.join("; ")}</p>}
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Recognised foods ({meal.foods.confidence} confidence)</p>
              <ul className="mt-1 flex flex-wrap gap-1.5">
                {Object.entries(meal.foods.foods).map(([food, sources]) => (
                  <li key={food}><Badge tone="green">{humanize(food)} <span className="text-emerald-600/70">· {sources.join(", ")}</span></Badge></li>
                ))}
                {meal.foods.excluded.map((f) => <li key={f}><Badge tone="red">not {humanize(f)}</Badge></li>)}
              </ul>
              {meal.foods.note && <p className="mt-1 text-xs text-slate-500">{meal.foods.note}</p>}
            </div>
          </div>
          {p.photo?.available && (
            <div className="flex gap-3 rounded-xl border border-slate-200 p-3">
              {meal.photo && (
                <Image src={photoUrl(meal.photo)} alt="Meal" width={112} height={112} unoptimized className="size-28 rounded-lg object-cover" />
              )}
              <div className="min-w-0 flex-1 space-y-1.5">
                <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Photo model (ViT, Food-101)</p>
                {(p.photo.top_k ?? []).map(([label, score]) => (
                  <div key={label} className="text-xs">
                    <div className="flex justify-between"><span>{humanize(label)}</span><span>{score.toFixed(2)}</span></div>
                    <div className="h-1.5 rounded-full bg-slate-100"><div className="h-full rounded-full bg-module-perception" style={{ width: `${score * 100}%` }} /></div>
                  </div>
                ))}
                <Badge tone={p.photo.confident ? "green" : "amber"}>{p.photo.confident ? "confident (≥ 0.5)" : "uncertain — not trusted on its own"}</Badge>
              </div>
            </div>
          )}
        </div>
      )}

      {p.voice && (
        <div className="rounded-xl bg-slate-50 p-3 text-sm">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Voice note → text ({p.voice.method})</p>
          <p className="mt-1 italic text-slate-700">“{p.voice.text || "(no speech recognised)"}”</p>
        </div>
      )}

      {p.text && p.text.entities.length > 0 && (
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Text → entities (rule-based NLP)</p>
          <ul className="mt-1 flex flex-wrap gap-1.5">
            {p.text.entities.map((e, i) => (
              <li key={`${e.text}-${i}`}>
                <Badge tone={e.negated ? "red" : e.type === "symptom" ? "amber" : e.type === "activity" ? "blue" : "green"}>
                  {e.negated && "not "}{e.text} → {humanize(e.concept)}
                </Badge>
              </li>
            ))}
          </ul>
        </div>
      )}

      {p.events.length > 0 && (
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Signal events</p>
          <ul className="mt-1 space-y-1 text-sm text-slate-700">
            {p.events.map((e, i) => (
              <li key={i}>{humanize(e.type)} · {fmtTime(e.start)} for {e.minutes} min</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
