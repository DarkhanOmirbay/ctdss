import Image from "next/image";

import { Badge, EmptyState } from "@/components/ui";
import { graphUrl } from "@/lib/api";
import { humanize } from "@/lib/format";
import type { RunPayload } from "@/lib/types";

export function KnowledgeTab({ k, runId }: { k: RunPayload["knowledge"]; runId: number }) {
  return (
    <div className="space-y-5">
      <div className="grid gap-5 lg:grid-cols-2">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Fired rules (forward chaining)</p>
          {k.fired.length ? (
            <ol className="mt-2 space-y-2">
              {k.fired.map((f) => (
                <li key={f.rule} className="rounded-xl border border-slate-200 p-3 text-sm">
                  <p className="font-medium text-slate-900"><Badge tone="blue">{f.rule}</Badge> {f.name}</p>
                  <p className="mt-1 break-words text-xs text-slate-600">{f.because}</p>
                </li>
              ))}
            </ol>
          ) : <EmptyState title="No rule fired" />}
        </div>
        <div className="space-y-4">
          {k.ranking.length > 0 && (
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Score(a) = Relevance + PreferenceFit − RiskPenalty</p>
              <table className="mt-2 w-full text-sm">
                <thead className="text-left text-xs text-slate-500">
                  <tr><th className="py-1 font-medium">Action</th><th className="font-medium">Rel.</th><th className="font-medium">Pref.</th><th className="font-medium">Risk</th><th className="font-medium">Score</th></tr>
                </thead>
                <tbody>
                  {k.ranking.map((a, i) => (
                    <tr key={a.action} className={i === 0 ? "font-semibold text-emerald-700" : "text-slate-700"}>
                      <td className="py-1 pr-2">{a.label}</td>
                      <td>{a.relevance.toFixed(1)}</td>
                      <td className={a.preference_fit < 0 ? "text-red-600" : a.preference_fit > 0 ? "text-emerald-600" : ""}>{a.preference_fit.toFixed(1)}</td>
                      <td>{a.risk_penalty.toFixed(1)}</td>
                      <td>{a.score.toFixed(1)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {k.contributors.length > 0 && (
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Why the meal caused a spike (graph paths)</p>
              <ul className="mt-1 space-y-1 font-mono text-xs text-slate-600">{k.contributors.map((c) => <li key={c}>{c}</li>)}</ul>
            </div>
          )}
          {k.evidence && (
            <p className="text-sm text-slate-700">
              Personal evidence: <strong>{humanize(k.evidence.alternative)}</strong> on {k.evidence.meal_time.slice(0, 10)} changed glucose by only {k.evidence.rise.toFixed(0)} mg/dL.
            </p>
          )}
        </div>
      </div>
      <figure className="overflow-hidden rounded-xl border border-slate-200 bg-white">
        <Image src={graphUrl(runId)} alt="Knowledge graph with the reasoning path highlighted" width={1400} height={850} unoptimized className="h-auto w-full" />
        <figcaption className="border-t border-slate-100 px-3 py-2 text-xs text-slate-500">Knowledge graph · highlighted: the path behind this decision</figcaption>
      </figure>
    </div>
  );
}
