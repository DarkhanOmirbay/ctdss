"use client";

import clsx from "clsx";
import { Pause, Play, Sparkles } from "lucide-react";
import { useEffect, useRef, useState, type FormEvent } from "react";

import { GlucoseChart } from "@/components/GlucoseChart";
import { PhotoInput } from "@/components/dashboard/PhotoInput";
import { RecentRuns } from "@/components/dashboard/RecentRuns";
import { VoiceRecorder } from "@/components/dashboard/VoiceRecorder";
import { ResultPanel } from "@/components/result/ResultPanel";
import { Alert, Badge, Button, Card, Spinner } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import { addMinutes, fmtDateTime, humanize, toInputValue } from "@/lib/format";
import type { RunDetail, Scenario } from "@/lib/types";
import { useApi } from "@/lib/use-api";

interface Fields {
  analysisTime: string;
  mealTime: string | null;
  text: string;
  sleep: string;
}

const REPLAY_STEP_MIN = 5;
const REPLAY_TICK_MS = 700;

function scenarioFields(s: Scenario | undefined): Fields {
  return {
    analysisTime: s?.analysis_time ?? "",
    mealTime: s?.meal_time ?? null,
    text: s?.text ?? "",
    sleep: s?.sleep_hours != null ? String(s.sleep_hours) : "",
  };
}

export function Dashboard() {
  const persona = useApi("persona", api.persona);
  const scenarios = useApi("scenarios", api.scenarios);
  const meals = useApi("meals", api.meals);
  const history = useApi("runs", (s) => api.runs(8, s));

  // The form shows the selected scenario's values unless the user edited them.
  const [scenarioId, setScenarioId] = useState<string | null>("E1");
  const [edits, setEdits] = useState<Partial<Fields>>({});
  const [consent, setConsent] = useState(false);
  const [useDatasetMedia, setUseDatasetMedia] = useState(true);
  const [photo, setPhoto] = useState<File | null>(null);
  const [voice, setVoice] = useState<File | null>(null);
  const [mediaKey, setMediaKey] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [result, setResult] = useState<RunDetail | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const resultRef = useRef<HTMLDivElement>(null);

  const scenario = scenarios.data?.find((s) => s.id === scenarioId);
  const defaults = scenarioFields(scenario);
  const fields: Fields = {
    analysisTime: edits.analysisTime ?? defaults.analysisTime,
    mealTime: edits.mealTime !== undefined ? edits.mealTime : defaults.mealTime,
    text: edits.text ?? defaults.text,
    sleep: edits.sleep ?? defaults.sleep,
  };
  const meal = meals.data?.find((m) => m.time === fields.mealTime) ?? null;
  const recordingEnd = persona.data?.recording.end;

  const glucose = useApi(fields.analysisTime ? `glucose:${fields.analysisTime}` : null, (s) => api.glucose(fields.analysisTime, 6, s));

  // accelerated replay: the clock moves 5 minutes per tick, like a live CGM feed
  const latest = useRef(fields.analysisTime);
  useEffect(() => {
    latest.current = fields.analysisTime;
  });
  useEffect(() => {
    if (!playing) return;
    const id = setInterval(() => {
      const next = addMinutes(latest.current, REPLAY_STEP_MIN);
      if (recordingEnd && next > recordingEnd) {
        setPlaying(false);
        return;
      }
      setEdits((e) => ({ ...e, analysisTime: next }));
    }, REPLAY_TICK_MS);
    return () => clearInterval(id);
  }, [playing, recordingEnd]);

  function resetMedia() {
    setPhoto(null);
    setVoice(null);
    setUseDatasetMedia(true);
    setMediaKey((k) => k + 1);
  }

  function selectScenario(id: string) {
    setPlaying(false);
    setScenarioId(id);
    setEdits({});
    setResult(null);
    setError(null);
    resetMedia();
  }

  /** Editing the meal or the time leaves the scripted scenario and starts a custom analysis. */
  function customize(patch: Partial<Fields>) {
    setEdits({ ...fields, ...patch });
    if (scenarioId) {
      setScenarioId(null);
      resetMedia();
    }
  }

  function togglePlay() {
    if (!playing) customize({});
    setPlaying((p) => !p);
  }

  async function analyze(e: FormEvent) {
    e.preventDefault();
    setPlaying(false);
    setSubmitting(true);
    setError(null);
    const form = new FormData();
    if (scenarioId) form.set("scenario_id", scenarioId);
    form.set("analysis_time", fields.analysisTime);
    if (fields.mealTime) form.set("meal_time", fields.mealTime);
    form.set("text", fields.text);
    if (fields.sleep) form.set("sleep_hours", fields.sleep);
    form.set("consent_media", String(consent));
    form.set("use_scenario_media", String(useDatasetMedia));
    if (photo) form.set("photo", photo);
    if (voice) form.set("voice", voice);
    try {
      const run = await api.createRun(form);
      setResult(run);
      history.reload();
      requestAnimationFrame(() => resultRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Ward could not analyse this. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  if (scenarios.error || persona.error) {
    return <Alert tone="error" title="Ward could not load your data">{scenarios.error ?? persona.error}</Alert>;
  }

  const p = persona.data;
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">Today with Ward</h1>
          {p ? (
            <p className="mt-1 text-sm text-slate-500">
              {p.user_id} · {p.age}-year-old {p.sex === "M" ? "man" : "woman"} · {p.condition} · HbA1c {p.hba1c}% · replaying{" "}
              {fmtDateTime(p.recording.start)} – {fmtDateTime(p.recording.end)}
            </p>
          ) : (
            <Spinner className="mt-1" />
          )}
        </div>
        <div className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 shadow-sm">
          <span className="text-xs uppercase tracking-wide text-slate-500">Replay clock</span>
          <span className="font-mono text-sm font-semibold text-navy-700" aria-live="polite">{fmtDateTime(fields.analysisTime)}</span>
          <Button type="button" variant="secondary" size="sm" onClick={togglePlay}
            icon={playing ? <Pause className="size-4" /> : <Play className="size-4" />} aria-label={playing ? "Pause replay" : "Play replay"}>
            {playing ? "Pause" : "Live replay"}
          </Button>
        </div>
      </div>

      <div>
        <p className="mb-2 text-xs font-medium uppercase tracking-wide text-slate-500">Demo situations</p>
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5">
          {(scenarios.data ?? []).map((s) => (
            <button key={s.id} type="button" onClick={() => selectScenario(s.id)} aria-pressed={scenarioId === s.id}
              className={clsx("rounded-xl border px-3 py-2.5 text-left text-sm transition-colors",
                scenarioId === s.id ? "border-navy-700 bg-navy-700 text-white shadow" : "border-slate-200 bg-white hover:border-navy-500")}>
              <span className={clsx("text-xs font-semibold", scenarioId === s.id ? "text-navy-200" : "text-navy-600")}>{s.id}</span>
              <span className="mt-0.5 block leading-snug">{s.title}</span>
            </button>
          ))}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.6fr_1fr]">
        <Card title="Glucose" subtitle="Six hours up to the replay clock — only data recorded so far is visible"
          actions={glucose.loading ? <Spinner label="" /> : null} className="flex flex-col" bodyClassName="flex-1">
          {glucose.data ? (
            <GlucoseChart data={glucose.data} marker={fields.analysisTime} fill />
          ) : glucose.error ? (
            <Alert tone="error">{glucose.error}</Alert>
          ) : (
            <Spinner label="Loading glucose…" className="h-[300px] justify-center" />
          )}
        </Card>

        <Card title="Log & analyse" subtitle={scenario ? `Scenario ${scenario.id} — edit anything you like` : "Custom analysis"}>
          <form onSubmit={analyze} className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-1">
              <label className="block text-sm font-medium text-slate-700">
                Meal
                <select value={fields.mealTime ?? ""} disabled={!meals.data}
                  onChange={(e) => {
                    const t = e.target.value || null;
                    customize(t ? { mealTime: t, analysisTime: addMinutes(t, 120) } : { mealTime: null });
                  }}
                  className="mt-1 block w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm">
                  <option value="">No meal (glucose only)</option>
                  {(meals.data ?? []).map((m) => (
                    <option key={m.time} value={m.time}>
                      {fmtDateTime(m.time)} · {humanize(m.meal_type)} · {m.carbs ?? "?"} g carbs
                    </option>
                  ))}
                </select>
              </label>
              <label className="block text-sm font-medium text-slate-700">
                Analyse at
                <input type="datetime-local" value={toInputValue(fields.analysisTime)} required
                  min={toInputValue(p?.recording.start)} max={toInputValue(p?.recording.end)}
                  onChange={(e) => e.target.value && customize({ analysisTime: `${e.target.value}:00` })}
                  className="mt-1 block w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
              </label>
            </div>

            <label className="block text-sm font-medium text-slate-700">
              What did you eat / how do you feel?
              <textarea value={fields.text} maxLength={2000} rows={3}
                onChange={(e) => setEdits({ ...edits, text: e.target.value })}
                placeholder="e.g. Chicken burrito with white rice. Then I sat at my desk."
                className="mt-1 block w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </label>

            <PhotoInput key={`p${mediaKey}`} datasetPhoto={meal?.photo ?? scenario?.photo ?? null} useDataset={useDatasetMedia}
              onUseDatasetChange={setUseDatasetMedia} onChange={setPhoto} />
            <VoiceRecorder key={`v${mediaKey}`} scenarioVoice={Boolean(scenario?.voice) && useDatasetMedia && !voice} onChange={setVoice} />

            <div className="grid grid-cols-2 gap-3">
              <label className="block text-sm font-medium text-slate-700">
                Sleep last night (h)
                <input type="number" min={0} max={16} step={0.5} value={fields.sleep}
                  onChange={(e) => setEdits({ ...edits, sleep: e.target.value })}
                  className="mt-1 block w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
              </label>
              <label className="flex items-end gap-2 pb-2 text-xs text-slate-600">
                <input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} className="mb-0.5" />
                Keep my raw photo (otherwise only food labels are stored)
              </label>
            </div>

            {error && <Alert tone="error">{error}</Alert>}
            <Button type="submit" size="lg" className="w-full" loading={submitting} disabled={!fields.analysisTime}
              icon={<Sparkles className="size-4" aria-hidden />}>
              {submitting ? "Ward is thinking…" : "Analyse with Ward"}
            </Button>
          </form>
        </Card>
      </div>

      <div ref={resultRef} className="scroll-mt-24" aria-live="polite">
        {result && <ResultPanel run={result} suggested={scenario?.suggested_feedback ?? null} onFeedback={history.reload} />}
      </div>

      <Card title="Recent analyses" actions={history.data?.length ? <Badge>{history.data.length}</Badge> : null}>
        <RecentRuns runs={history.data} loading={history.loading} error={history.error} />
      </Card>
    </div>
  );
}
