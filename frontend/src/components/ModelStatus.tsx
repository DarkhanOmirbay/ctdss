"use client";

import clsx from "clsx";
import { useEffect, useState } from "react";

import { api } from "@/lib/api";

/** Shows whether the photo and speech models are loaded; polls until they settle. */
export function ModelStatus() {
  const [status, setStatus] = useState<string | null>(null);

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout> | undefined;
    let cancelled = false;
    const poll = async () => {
      try {
        const h = await api.health();
        if (cancelled) return;
        setStatus(h.models);
        if (h.models === "loading" || h.models === "not loaded") timer = setTimeout(poll, 5000);
      } catch {
        if (!cancelled) timer = setTimeout(poll, 10000);
      }
    };
    poll();
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, []);

  if (!status) return null;
  const ready = status === "ready";
  const loading = status === "loading" || status === "not loaded";
  return (
    <span title={`Photo and voice models: ${status}`}
      className={clsx("hidden items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium lg:inline-flex",
        ready ? "bg-emerald-50 text-emerald-700" : loading ? "bg-amber-50 text-amber-800" : "bg-slate-100 text-slate-600")}>
      <span className={clsx("size-1.5 rounded-full", ready ? "bg-emerald-500" : loading ? "animate-pulse bg-amber-500" : "bg-slate-400")} />
      AI models {ready ? "ready" : loading ? "loading…" : status}
    </span>
  );
}
