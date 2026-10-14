"use client";

import clsx from "clsx";
import { useState } from "react";
import { Bar, BarChart, CartesianGrid, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { cell, fmt, records } from "@/components/decision/frame";
import { Alert, Card, Spinner, Tabs } from "@/components/ui";
import type { ApiError } from "@/lib/api";
import { humanize } from "@/lib/format";
import type { DecisionResult, DecisionSetup, Frame, Ranking } from "@/lib/types";

const BAR = "#1b7db5"; // one hue for both single-series charts (validated against the white surface)

type Tab = "inputs" | "wsm" | "topsis" | "policy";

export function DecisionResults({ setup, result, error, pending }: {
  setup: DecisionSetup;
  result?: DecisionResult;
  error?: ApiError;
  pending: boolean;
}) {
  const label = (id: string) => setup.alternatives.find((a) => a.alternative_id === id)?.label ?? id;

  if (error) {
    return (
      <Alert tone="error" title={error.message}>
        {error.errors.length > 0 && (
          <ul className="mt-1 list-inside list-disc">{error.errors.map((e) => <li key={e}>{e}</li>)}</ul>
        )}
        <p className="mt-1">Nothing is ranked until every value is valid; no value is guessed or repaired silently.</p>
      </Alert>
    );
  }
  if (!result) return <Spinner label="Calculating…" />;

  if (result.status === "blocked") {
    return (
      <Alert tone="warning" title={`Ranking blocked: upstream status “${humanize(result.eligibility.status)}”`}>
        Ward ranks routine actions only when its own decision is coaching. A safety alert, a needed confirmation, missing data
        or “no action” always come first, so all five options are excluded.
      </Alert>
    );
  }
  if (result.status === "empty") {
    return <Alert tone="warning" title="No option is eligible">Every action is excluded by the constraints above, so there is nothing to rank.</Alert>;
  }

  const cmp = result.comparison!;
  const ids = [...cmp.index].sort((a, b) => Number(cell(cmp, a, "WSM rank")) - Number(cell(cmp, b, "WSM rank")));
  const wsm = result.wsm_ranking!;
  const topsis = result.topsis_ranking!;
  const same = wsm.winners.join() === topsis.winners.join();

  return (
    <div className={clsx("space-y-6 transition-opacity", pending && "opacity-60")} aria-busy={pending}>
      {result.status === "single" && (
        <Alert tone="info" title="Only one option is eligible">
          {label(cmp.index[0])} is the only remaining option, so both scores are 0.5. It is the only choice, not a demonstrated winner.
        </Alert>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Winner method="Weighted Sum Model" ranking={wsm} label={label} />
        <Winner method="TOPSIS" ranking={topsis} label={label} />
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:col-span-2 lg:col-span-1">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Same winner?</p>
          <p className="mt-1 text-lg font-semibold text-slate-900" data-testid="same-winner">{same ? "Yes" : "No — the methods disagree"}</p>
          <p className="mt-1 text-sm text-slate-600">
            {result.eligibility.eligible_ids.length} of {setup.alternatives.length} options eligible · policy {result.policy_version}
          </p>
        </div>
      </div>

      <Card title="4 · Rankings compared" subtitle="Scores of the two methods mean different things — compare ranks, never average the scores">
        <div className="overflow-x-auto">
          <table className="w-full text-sm" data-testid="ranking-table">
            <thead className="text-left text-xs text-slate-500">
              <tr>
                <th className="py-2 font-medium">Alternative</th>
                <th className="py-2 text-right font-medium">WSM score</th>
                <th className="py-2 text-right font-medium">WSM rank</th>
                <th className="py-2 text-right font-medium">TOPSIS score</th>
                <th className="py-2 text-right font-medium">TOPSIS rank</th>
                <th className="py-2 text-right font-medium">Rank difference</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 tabular-nums">
              {ids.map((id) => {
                const diff = Number(cell(cmp, id, "Rank difference (TOPSIS − WSM)"));
                return (
                  <tr key={id}>
                    <td className="py-2 font-medium text-slate-900">{id} · {label(id)}</td>
                    <td className="py-2 text-right">{fmt(cell(cmp, id, "WSM score"))}</td>
                    <td className="py-2 text-right font-semibold">{cell(cmp, id, "WSM rank")}</td>
                    <td className="py-2 text-right">{fmt(cell(cmp, id, "TOPSIS score"))}</td>
                    <td className="py-2 text-right font-semibold">{cell(cmp, id, "TOPSIS rank")}</td>
                    <td className={clsx("py-2 text-right", diff !== 0 && "text-module-knowledge")}>{diff > 0 ? `+${diff}` : diff}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <div className="mt-4 rounded-xl bg-slate-50 p-4 text-sm leading-relaxed text-slate-700">
          <p className="font-medium text-slate-900">Why can the rankings differ?</p>
          <p className="mt-1">
            WSM rescales every criterion to its observed range (0–1), so the best value on a criterion counts fully however close
            the others are. TOPSIS divides each column by its Euclidean norm, keeping the relative spread, and ranks by distance
            to an ideal and an anti-ideal option. An option that is never bad on anything (e.g. very low time and effort) can be
            closest to the ideal without winning the weighted sum. The same weights therefore trade criteria off differently.
            Neither ranking proves which action improves health.
          </p>
        </div>
      </Card>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card title="WSM scores" subtitle="Weighted sum of min–max utilities">
          <ScoreChart frame={cmp} column="WSM score" ranking={wsm} label={label} />
        </Card>
        <Card title="TOPSIS scores" subtitle="Closeness to the ideal: C = D− / (D+ + D−)">
          <ScoreChart frame={cmp} column="TOPSIS score" ranking={topsis} label={label} />
        </Card>
      </div>

      <Card title="Utility heatmap" subtitle="Normalised WSM utilities: 1 = best observed value on that criterion, 0 = worst">
        <Heatmap frame={result.U!} setup={setup} label={label} />
      </Card>

      <Steps result={result} label={label} />
    </div>
  );
}

function Winner({ method, ranking, label }: { method: string; ranking: Ranking; label: (id: string) => string }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{method} picks</p>
      <p className="mt-1 text-lg font-semibold text-slate-900" data-testid={`winner-${method === "TOPSIS" ? "topsis" : "wsm"}`}>
        {ranking.winners.map(label).join(" = ")}
      </p>
      <p className="mt-1 text-sm text-slate-600">
        Order: {ranking.order.map((id) => id).join(" › ")}
        {ranking.winners.length > 1 && " (tie)"}
      </p>
    </div>
  );
}

function ScoreChart({ frame, column, ranking, label }: { frame: Frame; column: string; ranking: Ranking; label: (id: string) => string }) {
  const rows = ranking.order.map((id) => ({
    id,
    name: `${id} · ${label(id)}`,
    score: Number(cell(frame, id, column)),
    winner: ranking.winners.includes(id) ? "best" : "",
  }));
  return (
    <div style={{ height: 52 + rows.length * 36 }} role="img"
      aria-label={`${column}: ${rows.map((r) => `${r.name} ${r.score.toFixed(3)}`).join(", ")}`}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={rows} layout="vertical" margin={{ top: 4, right: 48, bottom: 4, left: 8 }} barCategoryGap={8}>
          <CartesianGrid horizontal={false} stroke="#e2e8f0" />
          <XAxis type="number" domain={[0, 1]} tickCount={6} tick={{ fontSize: 11, fill: "#64748b" }} />
          <YAxis type="category" dataKey="name" width={150} tick={{ fontSize: 12, fill: "#334155" }} />
          <Tooltip cursor={{ fill: "#f1f5f9" }} formatter={(v) => [Number(v).toFixed(6), column]} />
          <Bar dataKey="score" fill={BAR} maxBarSize={22} radius={[0, 4, 4, 0]} isAnimationActive={false}>
            <LabelList dataKey="winner" position="right" style={{ fontSize: 11, fill: "#334155", fontWeight: 600 }} />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

/** Sequential single-hue scale (light → Perception blue) for utilities in [0, 1]. */
function shade(v: number): string {
  const t = Math.max(0, Math.min(1, v));
  const from = [238, 246, 252];
  const to = [21, 95, 140];
  return `rgb(${from.map((f, i) => Math.round(f + (to[i] - f) * t)).join(",")})`;
}

function Heatmap({ frame, setup, label }: { frame: Frame; setup: DecisionSetup; label: (id: string) => string }) {
  const crit = setup.criteria.filter((c) => frame.columns.includes(c.key));
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-separate border-spacing-0.5 text-sm" data-testid="heatmap">
        <thead>
          <tr>
            <th />
            {crit.map((c) => (
              <th key={c.key} className="px-2 pb-1 text-left text-xs font-medium text-slate-500">
                {c.label} {c.direction === "benefit" ? "↑" : "↓"}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {frame.index.map((id) => (
            <tr key={id}>
              <th className="pr-3 text-left text-sm font-medium text-slate-800">{id} · {label(id)}</th>
              {crit.map((c) => {
                const v = Number(cell(frame, id, c.key));
                return (
                  <td key={c.key} title={`${label(id)} · ${c.label}: utility ${v.toFixed(3)}`}
                    className={clsx("rounded px-2 py-2 text-center tabular-nums", v > 0.55 ? "text-white" : "text-slate-800")}
                    style={{ background: shade(v) }}>
                    {v.toFixed(2)}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function FrameTable({ frame, caption, digits = 4, rowLabel }: { frame: Frame; caption: string; digits?: number; rowLabel?: (id: string) => string }) {
  return (
    <div className="overflow-x-auto">
      <p className="mb-1 text-xs font-medium uppercase tracking-wide text-slate-500">{caption}</p>
      <table className="w-full text-sm">
        <thead className="text-left text-xs text-slate-500">
          <tr>
            <th className="py-1.5 pr-3 font-medium" />
            {frame.columns.map((c) => <th key={c} className="py-1.5 pr-3 text-right font-medium">{humanize(c)}</th>)}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 tabular-nums">
          {frame.index.map((id, r) => (
            <tr key={id}>
              <td className="py-1.5 pr-3 font-medium text-slate-800">{rowLabel ? rowLabel(id) : humanize(String(id))}</td>
              {frame.data[r].map((v, c) => <td key={c} className="py-1.5 pr-3 text-right">{fmt(v, digits)}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const seriesFrame = (values: Record<string, number>, name: string): Frame => ({
  index: Object.keys(values), columns: [name], data: Object.values(values).map((v) => [v]),
});

function Steps({ result, label }: { result: DecisionResult; label: (id: string) => string }) {
  const [tab, setTab] = useState<Tab>("wsm");
  const alt = (id: string) => `${id} · ${label(id)}`;
  const t = result.topsis!;
  const excluded = records(result.eligibility.excluded);
  return (
    <Card title="5 · Every step of the calculation" subtitle="Computed by the Python engine; the CSV/JSON downloads contain the same numbers">
      <Tabs<Tab> value={tab} onChange={setTab} tabs={[
        { id: "inputs", label: "Inputs & weights" },
        { id: "wsm", label: "WSM steps" },
        { id: "topsis", label: "TOPSIS steps" },
        { id: "policy", label: "Constraints & notices" },
      ]} />
      <div className="mt-4 space-y-6">
        {tab === "inputs" && (
          <>
            <FrameTable frame={result.X!} caption="Decision matrix of the eligible options (raw values)" digits={2} rowLabel={alt} />
            <FrameTable frame={seriesFrame(result.inputs.weights, "weight")} caption="Validated weights (sum = 1)" />
          </>
        )}
        {tab === "wsm" && (
          <>
            <FrameTable frame={result.ranges!} caption="1. Range of each criterion over the eligible options" digits={2} />
            <p className="text-sm text-slate-600">
              2. Min–max normalisation: benefit <code>(x − min)/(max − min)</code>, cost <code>(max − x)/(max − min)</code>.
              A constant column gets 0.5.
            </p>
            <FrameTable frame={result.U!} caption="Normalised matrix U" rowLabel={alt} />
            <FrameTable frame={result.Q!} caption="3. Weighted contributions (U × weight); each row sums to the WSM score" rowLabel={alt} />
          </>
        )}
        {tab === "topsis" && (
          <>
            <FrameTable frame={seriesFrame(t.norms, "norm")} caption="1. Euclidean norm of each column" />
            <FrameTable frame={t.R} caption="Vector-normalised matrix R = x / norm" rowLabel={alt} />
            <FrameTable frame={t.V} caption="2. Weighted matrix V = R × weight" rowLabel={alt} />
            <FrameTable frame={t.ideals} caption="3–4. Ideal best (max benefit, min cost) and ideal worst" />
            <FrameTable frame={t.distances} caption="5–6. Distances D+ and D− and closeness C = D− / (D+ + D−)" rowLabel={alt} />
          </>
        )}
        {tab === "policy" && (
          <div className="space-y-4 text-sm text-slate-700">
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Excluded before normalisation</p>
              {excluded.length ? (
                <ul className="mt-1 space-y-1">{excluded.map((r) => <li key={String(r.alternative_id)}>{String(r.alternative_id)} · {String(r.label)}: {String(r.reason)}</li>)}</ul>
              ) : <p className="mt-1 text-slate-500">None — every option is eligible.</p>}
            </div>
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Notices</p>
              {result.notices.length ? <ul className="mt-1 space-y-1">{result.notices.map((n) => <li key={n}>{n}</li>)}</ul>
                : <p className="mt-1 text-slate-500">None.</p>}
            </div>
            <p className="text-slate-500">
              Ranks use full precision with competition ties (1, 1, 3). Policy {result.policy_version}. Ratings are illustrative
              teaching values, and the eligibility rules are a demonstration contract, not a clinical safety system.
            </p>
          </div>
        )}
      </div>
    </Card>
  );
}
