"use client";

import { ArrowLeft } from "lucide-react";
import Link from "next/link";

import { ResultPanel } from "@/components/result/ResultPanel";
import { Alert, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";

export function RunView({ id }: { id: string }) {
  const run = useApi(`run:${id}`, (s) => api.run(id, s));
  const runs = useApi("runs-status", (s) => api.runs(100, s));
  const status = runs.data?.find((r) => String(r.id) === id)?.status ?? null;
  return (
    <div className="space-y-4">
      <Link href="/history" className="inline-flex items-center gap-1 text-sm text-slate-600 hover:text-slate-900">
        <ArrowLeft className="size-4" aria-hidden /> History
      </Link>
      {run.error ? (
        <Alert tone="error" title="Analysis not found">{run.error}</Alert>
      ) : run.data ? (
        <ResultPanel run={run.data} feedbackStatus={status} onFeedback={runs.reload} />
      ) : (
        <Spinner />
      )}
    </div>
  );
}
