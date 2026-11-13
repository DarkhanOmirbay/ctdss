"use client";

import { RecentRuns } from "@/components/dashboard/RecentRuns";
import { Card } from "@/components/ui";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";

export function HistoryView() {
  const runs = useApi("history", (s) => api.runs(100, s));
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-slate-900">History</h1>
        <p className="mt-1 text-sm text-slate-500">Every analysis Ward ran for you, with what you answered.</p>
      </div>
      <Card>
        <RecentRuns runs={runs.data} loading={runs.loading} error={runs.error} />
      </Card>
    </div>
  );
}
