"use client";

import { Trash2 } from "lucide-react";
import { useState } from "react";

import { Alert, Badge, Button, Card, EmptyState, Spinner, Stat } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import { fmtDateTime, formatDuration, humanize, signed } from "@/lib/format";
import { useApi } from "@/lib/use-api";

// rows per long-term memory table; short labels so the five counters fit side by side
const TABLE_LABELS: Record<string, string> = {
  profile: "Profile",
  meal_events: "Meals",
  recommendations: "Decisions",
  feedback: "Feedback",
  preferences: "Preferences",
};

export function MemoryView() {
  const memory = useApi("memory", api.memory);
  const [confirming, setConfirming] = useState(false);
  const [forgetting, setForgetting] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  async function forget() {
    setForgetting(true);
    try {
      await api.forget();
      setMessage("Ward has forgotten everything it learned about you. Escalations already sent to your clinician are kept.");
      setConfirming(false);
      memory.reload();
    } catch (err) {
      setMessage(err instanceof ApiError ? err.message : "Could not erase your memory.");
    } finally {
      setForgetting(false);
    }
  }

  if (memory.error) return <Alert tone="error">{memory.error}</Alert>;
  if (!memory.data) return <Spinner />;
  const { working: w, long_term: lt } = memory.data;
  const prefs = Object.entries(lt.preferences);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-slate-900">What Ward remembers</h1>
        <p className="mt-1 text-sm text-slate-500">Short-term memory lives in Redis and expires; long-term memory lives in PostgreSQL until you erase it.</p>
      </div>
      {message && <Alert tone="success">{message}</Alert>}

      <div className="grid gap-6 lg:grid-cols-[1fr_1.4fr]">
        <Card title="Working memory" subtitle={`Expires in ${formatDuration(w.expires_in_seconds)}`}>
          <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-2 text-sm">
            <dt className="text-slate-500">Readings kept</dt><dd>{w.readings_kept}</dd>
            <dt className="text-slate-500">Window</dt><dd>{w.window ?? "—"}</dd>
            <dt className="text-slate-500">Selected items</dt><dd>{w.selected_items.join(", ") || "—"}</dd>
          </dl>
          <p className="mt-4 text-xs font-medium uppercase tracking-wide text-slate-500">Action history</p>
          {w.action_history.length ? (
            <ol className="mt-1 space-y-0.5 font-mono text-xs text-slate-600">{w.action_history.map((a, i) => <li key={i}>{a}</li>)}</ol>
          ) : <p className="text-sm text-slate-500">empty</p>}
        </Card>

        <Card title="Long-term memory">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
            {Object.entries(lt.counts).map(([k, v]) => <Stat key={k} label={TABLE_LABELS[k] ?? humanize(k)} value={v} />)}
          </div>
          <p className="mt-5 text-xs font-medium uppercase tracking-wide text-slate-500">Learned preferences</p>
          {prefs.length ? (
            <ul className="mt-1 flex flex-wrap gap-1.5">{prefs.map(([k, v]) => <li key={k}><Badge tone="red">{humanize(k)}: {v}</Badge></li>)}</ul>
          ) : <p className="text-sm text-slate-500">none yet — dismiss a suggestion with a reason and Ward will learn it</p>}
          {Object.keys(lt.action_feedback).length > 0 && (
            <p className="mt-3 text-sm text-slate-700">
              {Object.entries(lt.action_feedback).map(([a, c]) => `${humanize(a)}: ${Object.entries(c).map(([r, n]) => `${r} ${n}×`).join(", ")}`).join(" · ")}
            </p>
          )}
        </Card>
      </div>

      <Card title="Meals in memory" subtitle="Perceived meal responses, used to compare new meals with your own history">
        {lt.meals.length ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-left text-xs text-slate-500">
                <tr><th className="py-2 font-medium">Meal</th><th className="font-medium">Carbs</th><th className="font-medium">Rise</th><th className="font-medium">Foods</th><th className="font-medium">Activity</th><th className="font-medium">Source</th></tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {lt.meals.map((m) => (
                  <tr key={m.id}>
                    <td className="py-2">{fmtDateTime(m.meal_time)} · {humanize(m.meal_type)}</td>
                    <td>{m.carbs ?? "—"} g</td>
                    <td>{signed(m.rise)} mg/dL</td>
                    <td>{m.foods.length ? m.foods.map(humanize).join(", ") : <span className="text-slate-400">—</span>}</td>
                    <td>{m.activity ?? "—"}</td>
                    <td className="text-slate-500">{m.source}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : <EmptyState title="No meals stored">Run an analysis on the dashboard.</EmptyState>}
      </Card>

      <Card title="Forget me" subtitle="Right to be forgotten: erase long-term memory, working memory, stored photos and analysis history.">
        {confirming ? (
          <div className="flex flex-wrap items-center gap-3">
            <p className="text-sm text-slate-700">This cannot be undone. Continue?</p>
            <Button variant="danger" onClick={forget} loading={forgetting} icon={<Trash2 className="size-4" />}>Yes, erase everything</Button>
            <Button variant="ghost" onClick={() => setConfirming(false)}>Cancel</Button>
          </div>
        ) : (
          <Button variant="secondary" onClick={() => setConfirming(true)} icon={<Trash2 className="size-4" />}>Forget everything</Button>
        )}
      </Card>
    </div>
  );
}
