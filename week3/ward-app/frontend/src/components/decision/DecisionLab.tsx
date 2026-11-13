"use client";

import clsx from "clsx";
import { Download, RotateCcw, Scale } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import { DecisionResults } from "@/components/decision/DecisionResults";
import { records } from "@/components/decision/frame";
import { Alert, Badge, Button, Card, Spinner } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import { humanize } from "@/lib/format";
import { useApi } from "@/lib/use-api";
import type { DecisionBody, DecisionResult, DecisionScenario, DecisionSetup, Role } from "@/lib/types";

const FIELD_LABELS: Record<string, string> = {
  walking_feasible: "Walking is feasible",
  alternative_available: "An approved alternative meal is available",
  meal_order_applicable: "The order of meal components can change",
  starch_present: "The meal has a starch component",
  sugary_drink_present: "A sugary drink is planned",
  water_available: "Water is available",
};

const STATUS_TONE = { routine_eligible: "green", safety_alert: "red", no_action: "slate" } as const;

/** Recalculates on the server whenever the (debounced) inputs change; stale requests are aborted. */
function useAnalysis(bodyKey: string) {
  const [state, setState] = useState<{ key?: string; result?: DecisionResult; error?: ApiError }>({});
  useEffect(() => {
    const controller = new AbortController();
    api.analyzeDecision(JSON.parse(bodyKey) as DecisionBody, controller.signal).then(
      (result) => setState({ key: bodyKey, result }),
      (err: Error) => {
        if (err.name === "AbortError") return;
        setState({ key: bodyKey, error: err instanceof ApiError ? err : new ApiError(0, err.message) });
      },
    );
    return () => controller.abort();
  }, [bodyKey]);
  return { ...state, pending: state.key !== bodyKey };
}

function useDebounced<T>(value: T, ms: number): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), ms);
    return () => clearTimeout(t);
  }, [value, ms]);
  return debounced;
}

/** The scenario as the API expects it: without the display-only rationale and evidence. */
function withoutNotes(s: DecisionScenario): DecisionBody["scenario"] {
  const copy: Partial<DecisionScenario> = { ...s };
  delete copy.rationale;
  delete copy.evidence;
  return copy as DecisionBody["scenario"];
}

const toNumber = (s: string): number | null => (s.trim() === "" || !Number.isFinite(Number(s)) ? null : Number(s));

export function DecisionLab({ role }: { role: Role }) {
  const setup = useApi("decision-setup", api.decisionSetup);
  const context = useApi(role === "patient" ? "decision-context" : null, api.decisionContext);
  if (setup.error) return <Alert tone="error">{setup.error}</Alert>;
  if (!setup.data) return <Spinner label="Loading the decision matrix…" />;
  return <Lab setup={setup.data} wardScenario={context.data?.scenario ?? null} />;
}

function initialMatrix(setup: DecisionSetup) {
  return Object.fromEntries(setup.alternatives.map((a) => [a.alternative_id,
    Object.fromEntries(setup.criteria.map((c) => [c.key, String(a[c.key])]))]));
}
const initialWeights = (setup: DecisionSetup) => Object.fromEntries(setup.criteria.map((c) => [c.key, String(c.weight)]));

function Lab({ setup, wardScenario }: { setup: DecisionSetup; wardScenario: DecisionScenario | null }) {
  const [matrix, setMatrix] = useState(() => initialMatrix(setup));
  const [weights, setWeights] = useState(() => initialWeights(setup));
  const [preset, setPreset] = useState("Baseline");
  const [scenarioId, setScenarioId] = useState("baseline");
  const [overrides, setOverrides] = useState<Record<string, Partial<DecisionScenario>>>({});
  const [weightNote, setWeightNote] = useState<string | null>(null);

  const scenarios = useMemo(() => [...(wardScenario ? [wardScenario] : []), ...setup.scenarios], [wardScenario, setup.scenarios]);
  const base = scenarios.find((s) => s.id === scenarioId) ?? setup.scenarios[0];
  const scenario: DecisionScenario = { ...base, ...overrides[base.id] };
  const patch = (p: Partial<DecisionScenario>) => setOverrides((o) => ({ ...o, [base.id]: { ...o[base.id], ...p } }));

  const body: DecisionBody = {
    alternatives: setup.alternatives.map((a) => ({
      alternative_id: a.alternative_id,
      values: Object.fromEntries(setup.criteria.map((c) => [c.key, toNumber(matrix[a.alternative_id][c.key])])),
    })),
    weights: Object.fromEntries(setup.criteria.map((c) => [c.key, toNumber(weights[c.key])])),
    scenario: withoutNotes(scenario),
  };
  const bodyKey = useDebounced(JSON.stringify(body), 250);
  const analysis = useAnalysis(bodyKey);

  const total = setup.criteria.reduce((sum, c) => sum + (toNumber(weights[c.key]) ?? 0), 0);
  const excluded = new Map(
    (analysis.result ? records(analysis.result.eligibility.excluded) : []).map((r) => [String(r.alternative_id), String(r.reason)]),
  );

  function applyPreset(name: string) {
    setPreset(name);
    setWeightNote(null);
    const w = setup.presets[name];
    if (w) setWeights(Object.fromEntries(Object.entries(w).map(([k, v]) => [k, String(v)])));
  }

  async function normalizeEntered() {
    try {
      const res = await api.normalizeWeights(body.weights);
      // full precision: rounding for display would break the sum-to-1 check
      setWeights(Object.fromEntries(Object.entries(res.weights).map(([k, v]) => [k, String(v)])));
      setPreset("Custom");
      setWeightNote("Weights divided by their total so they sum to 1.");
    } catch (err) {
      setWeightNote(err instanceof ApiError ? err.errors.join(" ") || err.message : "Could not normalise the weights.");
    }
  }

  function reset() {
    setMatrix(initialMatrix(setup));
    setWeights(initialWeights(setup));
    setPreset("Baseline");
    setScenarioId("baseline");
    setOverrides({});
    setWeightNote(null);
  }

  async function download(format: "csv" | "json") {
    try {
      const blob = await api.exportDecision(body, format);
      const url = URL.createObjectURL(blob);
      const a = Object.assign(document.createElement("a"), { href: url, download: `ward-decision.${format}` });
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      /* the results panel already shows why the current inputs cannot be exported */
    }
  }

  const exportable = !analysis.error && !analysis.pending && analysis.result !== undefined;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-navy-500">Assignment 4 · multi-criteria decision support</p>
          <h1 className="mt-1 flex items-center gap-2 text-2xl font-semibold text-slate-900">
            <Scale className="size-6 text-navy-600" aria-hidden />
            Decision Lab
          </h1>
          <p className="mt-1 max-w-3xl text-sm text-slate-500">
            Which routine action fits best? Ward&apos;s five coaching actions are ranked on five criteria with the Weighted Sum
            Model and TOPSIS. Every change recalculates on the server; the final choice stays with the user.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="secondary" size="sm" onClick={() => download("csv")} disabled={!exportable} icon={<Download className="size-4" aria-hidden />}>CSV</Button>
          <Button variant="secondary" size="sm" onClick={() => download("json")} disabled={!exportable} icon={<Download className="size-4" aria-hidden />}>JSON</Button>
          <Button variant="ghost" size="sm" onClick={reset} icon={<RotateCcw className="size-4" aria-hidden />}>Reset</Button>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.7fr_1fr]">
        <Card title="1 · Decision matrix" subtitle="Values for each alternative. ↑ benefit: more is better · ↓ cost: less is better">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-left text-xs text-slate-500">
                <tr>
                  <th className="py-2 pr-3 font-medium">Alternative</th>
                  {setup.criteria.map((c) => (
                    <th key={c.key} className="px-1 py-2 font-medium">
                      <span className="block text-slate-700">{c.label}</span>
                      <span className={c.direction === "benefit" ? "text-module-output" : "text-module-knowledge"}>
                        {c.direction === "benefit" ? "↑ benefit" : "↓ cost"}
                      </span>{" "}
                      · {c.unit}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {setup.alternatives.map((a) => {
                  const reason = excluded.get(a.alternative_id);
                  return (
                    <tr key={a.alternative_id} className={clsx(reason && "bg-slate-50/80")}>
                      <td className="py-2 pr-3 align-top">
                        <span className={clsx("font-medium", reason ? "text-slate-400" : "text-slate-900")}>
                          {a.alternative_id} · {a.label}
                        </span>
                        {reason && <span className="mt-0.5 block text-xs text-red-700">Excluded: {reason}</span>}
                      </td>
                      {setup.criteria.map((c) => (
                        <td key={c.key} className="px-1 py-2 align-top">
                          <input type="number" inputMode="decimal" min={c.lower} max={c.upper} step="any"
                            aria-label={`${a.label} ${c.label}`} value={matrix[a.alternative_id][c.key]}
                            onChange={(e) => setMatrix((m) => ({ ...m, [a.alternative_id]: { ...m[a.alternative_id], [c.key]: e.target.value } }))}
                            className="w-20 rounded-lg border border-slate-300 px-2 py-1.5 text-right tabular-nums" />
                        </td>
                      ))}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <p className="mt-3 text-xs text-slate-500">
            Ratings are 0–10 points, time is in minutes. Illustrative teaching values: support is information about
            applicability, not proven health benefit; effort is practical complexity without the time.
          </p>
        </Card>

        <Card title="2 · Weights" subtitle="How much each criterion matters; they must sum to 1">
          <label className="block text-sm font-medium text-slate-700">
            Preset
            <select value={preset} onChange={(e) => applyPreset(e.target.value)}
              className="mt-1 block w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm">
              {Object.keys(setup.presets).map((p) => <option key={p}>{p}</option>)}
              <option value="Custom" disabled>Custom</option>
            </select>
          </label>
          <ul className="mt-4 space-y-3">
            {setup.criteria.map((c) => {
              const w = toNumber(weights[c.key]) ?? 0;
              return (
                <li key={c.key}>
                  <div className="flex items-center justify-between gap-3">
                    <label htmlFor={`w-${c.key}`} className="text-sm text-slate-700">{c.label}</label>
                    <input id={`w-${c.key}`} type="number" step="0.05" min={0} inputMode="decimal" value={weights[c.key]}
                      onChange={(e) => { setWeights((ws) => ({ ...ws, [c.key]: e.target.value })); setPreset("Custom"); setWeightNote(null); }}
                      className="w-24 rounded-lg border border-slate-300 px-2 py-1 text-right text-sm tabular-nums" />
                  </div>
                  <div className="mt-1 h-1.5 overflow-hidden rounded-full bg-slate-100" aria-hidden>
                    <div className="h-full rounded-full bg-module-perception" style={{ width: `${Math.min(100, Math.max(0, w * 100))}%` }} />
                  </div>
                </li>
              );
            })}
          </ul>
          <div className="mt-4 flex flex-wrap items-center justify-between gap-2 text-sm">
            <span className={clsx("tabular-nums", Math.abs(total - 1) < 1e-9 ? "text-emerald-700" : "font-medium text-red-700")}>
              Total {total.toFixed(6)} {Math.abs(total - 1) < 1e-9 ? "✓" : "· must be 1"}
            </span>
            <Button variant="secondary" size="sm" onClick={normalizeEntered}>Normalize entered weights</Button>
          </div>
          {weightNote && <p className="mt-2 text-xs text-slate-500">{weightNote}</p>}
        </Card>
      </div>

      <Card title="3 · Decision context and constraints" subtitle="Constraints remove options before normalisation; only a routine (coaching) situation may be ranked">
        <div className="grid gap-6 lg:grid-cols-3">
          <div>
            <label className="block text-sm font-medium text-slate-700">
              Situation
              <select value={base.id} onChange={(e) => setScenarioId(e.target.value)} aria-label="Situation"
                className="mt-1 block w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm">
                {scenarios.map((s) => <option key={s.id} value={s.id}>{s.title}</option>)}
              </select>
            </label>
            <p className="mt-3 flex items-center gap-2 text-sm text-slate-600">
              Upstream status <Badge tone={STATUS_TONE[scenario.status as keyof typeof STATUS_TONE] ?? "amber"}>{humanize(scenario.status)}</Badge>
            </p>
            {base.rationale && <p className="mt-2 text-sm text-slate-500">{base.rationale}</p>}
            {base.evidence && (
              <ul className="mt-2 space-y-1 text-xs text-slate-600">
                {base.evidence.map((e) => <li key={e}>• {e}</li>)}
              </ul>
            )}
            {!wardScenario && (
              <p className="mt-3 text-xs text-slate-400">Run an analysis on the dashboard to add a situation derived from Ward&apos;s latest decision.</p>
            )}
          </div>
          <fieldset>
            <legend className="text-sm font-medium text-slate-700">Feasibility</legend>
            <div className="mt-2 space-y-2">
              {Object.entries(FIELD_LABELS).map(([field, label]) => (
                <label key={field} className="flex items-start gap-2 text-sm text-slate-700">
                  <input type="checkbox" className="mt-0.5" checked={Boolean(scenario[field as keyof DecisionScenario])}
                    onChange={(e) => patch({ [field]: e.target.checked })} />
                  {label}
                </label>
              ))}
            </div>
          </fieldset>
          <fieldset>
            <legend className="text-sm font-medium text-slate-700">The user rules out</legend>
            <div className="mt-2 space-y-2">
              {setup.alternatives.map((a) => (
                <label key={a.action_id} className="flex items-center gap-2 text-sm text-slate-700">
                  <input type="checkbox" checked={scenario.prohibited_actions.includes(a.action_id)}
                    onChange={(e) => patch({ prohibited_actions: e.target.checked
                      ? [...scenario.prohibited_actions, a.action_id]
                      : scenario.prohibited_actions.filter((x) => x !== a.action_id) })} />
                  {a.label}
                </label>
              ))}
            </div>
            <label className="mt-4 flex items-center gap-2 text-sm text-slate-700">
              <input type="checkbox" checked={scenario.max_time_min !== null}
                onChange={(e) => patch({ max_time_min: e.target.checked ? 15 : null })} />
              At most
              <input type="number" min={0} step={1} aria-label="Maximum additional minutes" disabled={scenario.max_time_min === null}
                value={scenario.max_time_min ?? 15} onChange={(e) => patch({ max_time_min: toNumber(e.target.value) ?? 0 })}
                className="w-16 rounded-lg border border-slate-300 px-2 py-1 text-right disabled:bg-slate-50 disabled:text-slate-400" />
              extra minutes
            </label>
          </fieldset>
        </div>
      </Card>

      <DecisionResults setup={setup} result={analysis.error ? undefined : analysis.result} error={analysis.error}
        pending={analysis.pending} />
    </div>
  );
}
