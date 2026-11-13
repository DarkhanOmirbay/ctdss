"use client";

import { ThumbsDown, ThumbsUp } from "lucide-react";
import { useState } from "react";

import { Alert, Button } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import { humanize } from "@/lib/format";
import type { FeedbackResponse, FeedbackResult } from "@/lib/types";

export function FeedbackBar({
  recommendationId,
  suggested,
  initialStatus,
  onSaved,
}: {
  recommendationId: number;
  suggested: { response: FeedbackResponse; note: string } | null;
  initialStatus: string | null;
  onSaved?: () => void;
}) {
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState<FeedbackResponse | null>(null);
  const [saved, setSaved] = useState<FeedbackResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function send(response: FeedbackResponse) {
    setBusy(response);
    setError(null);
    try {
      setSaved(await api.feedback(recommendationId, response, note.trim() || undefined));
      onSaved?.();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not save your feedback.");
    } finally {
      setBusy(null);
    }
  }

  if (saved || (initialStatus && initialStatus !== "delivered")) {
    const barriers = saved?.barriers.filter((b) => !b.startsWith("context:")) ?? [];
    return (
      <Alert tone="success" title={`Feedback saved: ${saved?.status ?? initialStatus}`}>
        {barriers.length
          ? <>Ward will remember: <strong>{barriers.map(humanize).join(", ")}</strong> is hard {saved?.context}. Its next suggestion will take this into account.</>
          : "Stored in long-term memory."}
      </Alert>
    );
  }

  return (
    <div className="rounded-2xl border border-slate-200 p-4">
      <p className="text-sm font-medium text-slate-800">Will this work for you?</p>
      {suggested && (
        <p className="mt-1 text-xs text-slate-500">
          Demo script: {suggested.response} with “{suggested.note}”{" "}
          <button type="button" className="font-medium text-navy-600 underline" onClick={() => setNote(suggested.note)}>use it</button>
        </p>
      )}
      <div className="mt-3 flex flex-col gap-2 sm:flex-row">
        <input value={note} onChange={(e) => setNote(e.target.value)} maxLength={500} aria-label="Comment"
          placeholder="Optional comment, e.g. “I can't walk after lunch, I'm at work.”"
          className="min-w-0 flex-1 rounded-xl border border-slate-300 px-3 py-2 text-sm" />
        <div className="flex gap-2">
          <Button type="button" variant="secondary" onClick={() => send("accepted")} loading={busy === "accepted"} disabled={busy !== null}
            icon={<ThumbsUp className="size-4" />}>Accept</Button>
          <Button type="button" variant="secondary" onClick={() => send("dismissed")} loading={busy === "dismissed"} disabled={busy !== null}
            icon={<ThumbsDown className="size-4" />}>Dismiss</Button>
        </div>
      </div>
      {error && <Alert tone="error" className="mt-3">{error}</Alert>}
    </div>
  );
}
