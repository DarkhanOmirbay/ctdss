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
            <Link href={`/runs/${r.id}`} className="flex flex-wrap items-center gap-x-3 gap-y-1 py-3 hover:bg-slate-50 sm:gap-x-4">
              <span className="text-xs text-slate-500 sm:w-36 sm:shrink-0">{fmtDateTime(r.analysis_time)}</span>
              <Badge tone={meta.tone}>{meta.label}</Badge>
              {/* its own line on phones, the remaining width on larger screens */}
              <span className="order-last basis-full truncate text-sm text-slate-700 sm:order-none sm:min-w-0 sm:flex-1">{r.message}</span>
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
