"use client";

import { ChevronRight } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { Alert, Badge, Card, EmptyState, Spinner, Tabs } from "@/components/ui";
import { api } from "@/lib/api";
import { fmtDateTime } from "@/lib/format";
import { useApi } from "@/lib/use-api";

type Filter = "open" | "reviewed" | "all";

export function EscalationList() {
  const [filter, setFilter] = useState<Filter>("open");
  const list = useApi(`escalations:${filter}`, (s) => api.escalations(filter, s));
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-slate-900">Escalations</h1>
        <p className="mt-1 text-sm text-slate-500">Situations that left Ward&apos;s autonomous pathway and need professional review.</p>
      </div>
      <Card bodyClassName="p-0">
        <div className="px-5 pt-3">
          <Tabs<Filter> value={filter} onChange={setFilter} tabs={[{ id: "open", label: "Open" }, { id: "reviewed", label: "Reviewed" }, { id: "all", label: "All" }]} />
        </div>
        <div className="p-5">
          {list.error ? <Alert tone="error">{list.error}</Alert> : !list.data ? <Spinner /> : !list.data.length ? (
            <EmptyState title={filter === "open" ? "No open escalations" : "Nothing here"}>
              Escalations appear when a patient analysis finds a confirmed low (scenario E4 in the demo).
            </EmptyState>
          ) : (
            <ul className="divide-y divide-slate-100">
              {list.data.map((e) => (
                <li key={e.id}>
                  <Link href={`/clinician/${e.id}`} className="flex items-center gap-4 py-3 hover:bg-slate-50">
                    <Badge tone={e.status === "open" ? "red" : "green"}>{e.status}</Badge>
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium text-slate-900">{e.patient_id} · {e.reason}</p>
                      <p className="text-xs text-slate-500">event at {fmtDateTime(e.analysis_time)} · raised {fmtDateTime(e.created_at)}</p>
                    </div>
                    <ChevronRight className="size-4 text-slate-400" aria-hidden />
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </div>
      </Card>
    </div>
  );
}
