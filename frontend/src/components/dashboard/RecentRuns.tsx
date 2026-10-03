import Link from "next/link";

import { Alert, Badge, EmptyState, Spinner } from "@/components/ui";
import { decisionMeta, fmtDateTime } from "@/lib/format";
import type { RunSummary } from "@/lib/types";

const STATUS_TONE: Record<string, "green" | "red" | "slate"> = { accepted: "green", completed: "green", dismissed: "red" };

export function RecentRuns({ runs, loading, error }: { runs?: RunSummary[]; loading: boolean; error?: string }) {
  if (error) return <Alert tone="error">{error}</Alert>;
  if (!runs) return loading ? <Spinner /> : null;
  if (!runs.length) return <EmptyState title="No analyses yet">Pick a situation above and press “Analyse with Ward”.</EmptyState>;
  return (
    <ul className="divide-y divide-slate-100">
      {runs.map((r) => {
        const meta = decisionMeta(r.decision);
        return (
          <li key={r.id}>
            <Link href={`/runs/${r.id}`} className="flex flex-wrap items-center gap-x-4 gap-y-1 py-3 hover:bg-slate-50">
              <span className="w-36 shrink-0 text-xs text-slate-500">{fmtDateTime(r.analysis_time)}</span>
              <Badge tone={meta.tone}>{meta.label}</Badge>
              <span className="min-w-0 flex-1 truncate text-sm text-slate-700">{r.message}</span>
              <span className="text-xs text-slate-400">{r.scenario_id}</span>
              {r.status && r.status !== "delivered" && <Badge tone={STATUS_TONE[r.status] ?? "slate"}>{r.status}</Badge>}
              {r.escalation_id && <Badge tone="red">escalated</Badge>}
            </Link>
          </li>
        );
      })}
    </ul>
  );
}
