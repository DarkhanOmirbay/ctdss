"use client";

import { Alert, Badge, Card, EmptyState, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { fmtDateTime, humanize } from "@/lib/format";
import { useApi } from "@/lib/use-api";

export function AuditTable() {
  const audit = useApi("audit", api.audit);
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-slate-900">Audit trail</h1>
        <p className="mt-1 text-sm text-slate-500">Who accessed or changed health data, and when.</p>
      </div>
      <Card bodyClassName="p-0">
        {audit.error ? <Alert tone="error" className="m-5">{audit.error}</Alert> : !audit.data ? <Spinner className="p-5" /> : !audit.data.length ? (
          <div className="p-5"><EmptyState title="No events yet" /></div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
                <tr><th className="px-5 py-2 font-medium">Time</th><th className="font-medium">User</th><th className="font-medium">Action</th><th className="font-medium">Target</th><th className="pr-5 font-medium">Detail</th></tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {audit.data.map((a) => (
                  <tr key={a.id}>
                    <td className="whitespace-nowrap px-5 py-2 text-slate-600">{fmtDateTime(a.created_at)}</td>
                    <td>{a.username ?? <span className="text-slate-400">anonymous</span>}</td>
                    <td><Badge tone={a.action.includes("fail") ? "red" : "slate"}>{humanize(a.action)}</Badge></td>
                    <td className="text-slate-600">{a.target ?? "—"}</td>
                    <td className="max-w-xs truncate pr-5 font-mono text-xs text-slate-500" title={a.detail ? JSON.stringify(a.detail) : ""}>
                      {a.detail ? JSON.stringify(a.detail) : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
