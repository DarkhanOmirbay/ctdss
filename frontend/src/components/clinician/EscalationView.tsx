"use client";

import { ArrowLeft, CheckCheck, FileDown } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { GlucoseChart } from "@/components/GlucoseChart";
import { Alert, Badge, Button, Card, Spinner } from "@/components/ui";
import { ApiError, api, escalationPdfUrl } from "@/lib/api";
import { fmtDateTime } from "@/lib/format";
import type { EscalationSummary } from "@/lib/types";
import { useApi } from "@/lib/use-api";

export function EscalationView({ id }: { id: string }) {
  const esc = useApi(`escalation:${id}`, (s) => api.escalation(id, s));
  const end = esc.data?.window.end;
  const glucose = useApi(end ? `glucose:${end}` : null, (s) => api.glucose(end!, 4, s));
  const [reviewed, setReviewed] = useState<EscalationSummary | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function markReviewed() {
    setBusy(true);
    setError(null);
    try {
      setReviewed(await api.reviewEscalation(Number(id)));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not update the escalation.");
    } finally {
      setBusy(false);
    }
  }

  if (esc.error) return <Alert tone="error" title="Escalation not found">{esc.error}</Alert>;
  if (!esc.data) return <Spinner />;
  const e = esc.data;
  const status = reviewed?.status ?? e.status;

  return (
    <div className="space-y-6">
      <Link href="/clinician" className="inline-flex items-center gap-1 text-sm text-slate-600 hover:text-slate-900">
        <ArrowLeft className="size-4" aria-hidden /> Escalations
      </Link>
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">{e.patient_id} · professional review</h1>
          <p className="mt-1 text-sm text-slate-500">Raised {fmtDateTime(e.created_at)} · event at {fmtDateTime(e.analysis_time)}</p>
        </div>
        <div className="flex items-center gap-2">
          <Badge tone={status === "open" ? "red" : "green"}>{status}</Badge>
          <a href={escalationPdfUrl(e.id)} className="inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-800 hover:bg-slate-50">
            <FileDown className="size-4" aria-hidden /> PDF summary
          </a>
          {status === "open" && <Button onClick={markReviewed} loading={busy} icon={<CheckCheck className="size-4" />}>Mark reviewed</Button>}
        </div>
      </div>
      {error && <Alert tone="error">{error}</Alert>}

      <div className="grid gap-6 lg:grid-cols-[1fr_1.3fr]">
        <Card title="Summary">
          <dl className="space-y-3 text-sm">
            {Object.entries(e.summary).map(([k, v]) => (
              <div key={k}>
                <dt className="text-xs font-medium uppercase tracking-wide text-slate-500">{k}</dt>
                <dd className="mt-0.5 text-slate-800">{v}</dd>
              </div>
            ))}
          </dl>
        </Card>
        <div className="space-y-6">
          <Card title="Glucose around the event">
            {glucose.data ? <GlucoseChart data={glucose.data} marker={e.analysis_time} height={260} /> : <Spinner />}
          </Card>
          <Card title="What the patient saw">
            <p className="text-sm text-slate-800">{e.message}</p>
            <ul className="mt-3 space-y-1 text-xs text-slate-600">{e.explanation.rules.map((r) => <li key={r}>• {r}</li>)}</ul>
          </Card>
        </div>
      </div>
    </div>
  );
}
