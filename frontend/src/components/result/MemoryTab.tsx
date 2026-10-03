import { Badge } from "@/components/ui";
import { fmtDateTime, humanize, signed } from "@/lib/format";
import type { RunPayload, StoredMeal } from "@/lib/types";

function MealList({ title, meals }: { title: string; meals?: StoredMeal[] }) {
  if (!meals?.length) return null;
  return (
    <div>
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{title}</p>
      <ul className="mt-1 space-y-1 text-sm text-slate-700">
        {meals.map((m) => (
          <li key={m.meal_time}>
            {fmtDateTime(m.meal_time)} · {humanize(m.meal_type)} · {m.carbs ?? "?"} g carbs · rise <strong>{signed(m.rise)} mg/dL</strong>
            {m.foods.length > 0 && <span className="text-slate-500"> · {m.foods.map(humanize).join(", ")}</span>}
          </li>
        ))}
      </ul>
    </div>
  );
}

export function MemoryTab({ m }: { m: RunPayload["memory"] }) {
  const w = m.working;
  const prefs = Object.entries(m.retrieved.preferences ?? {});
  const feedback = Object.entries(m.retrieved.action_feedback ?? {});
  return (
    <div className="grid gap-5 lg:grid-cols-2">
      <div className="space-y-3 rounded-xl border border-slate-200 p-4">
        <p className="text-sm font-semibold text-slate-900">Working memory <span className="font-normal text-slate-500">· Redis, expires after 3 h</span></p>
        <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
          <dt className="text-slate-500">Readings kept</dt><dd>{String(w.readings_kept ?? "—")}</dd>
          <dt className="text-slate-500">Window</dt><dd>{String(w.window ?? "—")}</dd>
          <dt className="text-slate-500">Selected items</dt><dd>{(w.selected_items as string[] | undefined)?.join(", ") || "—"}</dd>
        </dl>
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Action history</p>
          <ol className="mt-1 space-y-0.5 font-mono text-xs text-slate-600">
            {((w.action_history as string[] | undefined) ?? []).map((a, i) => <li key={i}>{a}</li>)}
          </ol>
        </div>
      </div>
      <div className="space-y-3 rounded-xl border border-slate-200 p-4">
        <p className="text-sm font-semibold text-slate-900">Long-term memory <span className="font-normal text-slate-500">· PostgreSQL</span></p>
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Retrieved preferences</p>
          {prefs.length ? (
            <ul className="mt-1 flex flex-wrap gap-1.5">{prefs.map(([k, v]) => <li key={k}><Badge tone="red">{humanize(k)}: {v}</Badge></li>)}</ul>
          ) : <p className="text-sm text-slate-500">none yet</p>}
        </div>
        {feedback.length > 0 && (
          <div>
            <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Earlier feedback</p>
            <ul className="mt-1 text-sm text-slate-700">
              {feedback.map(([action, counts]) => (
                <li key={action}>{humanize(action)}: {Object.entries(counts).map(([r, n]) => `${r} ${n}×`).join(", ")}</li>
              ))}
            </ul>
          </div>
        )}
        <MealList title="Similar meals" meals={m.retrieved.similar_meals} />
        <MealList title="Meals that did not raise glucose" meals={m.retrieved.stable_meals} />
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Written</p>
          <ul className="mt-1 space-y-0.5 text-xs text-slate-600">{m.written.map((x) => <li key={x}>• {x}</li>)}</ul>
        </div>
      </div>
    </div>
  );
}
