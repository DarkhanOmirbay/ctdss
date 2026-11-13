import type { Decision } from "./types";

// Dataset timestamps are local wall-clock times without a zone; parsing them without a "Z"
// keeps them as local time, so they display exactly as recorded.
const dateTime = new Intl.DateTimeFormat("en-GB", {
  weekday: "short",
  day: "numeric",
  month: "short",
  hour: "2-digit",
  minute: "2-digit",
  hour12: false,
});
const timeOnly = new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", hour12: false });
const dayOnly = new Intl.DateTimeFormat("en-GB", { weekday: "short", day: "numeric", month: "short" });

export const fmtDateTime = (iso: string | null | undefined) => (iso ? dateTime.format(new Date(iso)) : "—");
export const fmtTime = (iso: string | number) => timeOnly.format(new Date(iso));
export const fmtDay = (iso: string) => dayOnly.format(new Date(iso));

/** "2022-04-03T13:45:00" → value for <input type="datetime-local"> */
export const toInputValue = (iso: string | null | undefined) => (iso ? iso.slice(0, 16) : "");

/** Adds minutes to a local ISO timestamp and returns a local ISO timestamp (no zone). */
export function addMinutes(iso: string, minutes: number): string {
  const d = new Date(iso);
  d.setMinutes(d.getMinutes() + minutes);
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}:00`;
}

export const mg = (v: number | null | undefined, digits = 0) =>
  v === null || v === undefined || Number.isNaN(v) ? "—" : `${v.toFixed(digits)} mg/dL`;

export const signed = (v: number | null | undefined) =>
  v === null || v === undefined ? "—" : `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(0)}`;

export const pct = (v: number | null | undefined) => (v === null || v === undefined ? "—" : `${Math.round(v * 100)}%`);

export const humanize = (s: string) => s.replace(/[_:]/g, " ").replace(/\s+/g, " ").trim();

export type Tone = "green" | "slate" | "amber" | "red" | "blue";

export const DECISIONS: Record<Decision, { label: string; tone: Tone }> = {
  coaching: { label: "Coaching", tone: "green" },
  no_action: { label: "No action needed", tone: "slate" },
  request_more_data: { label: "More data needed", tone: "amber" },
  request_fingerstick_check: { label: "Fingerstick check", tone: "amber" },
  safety_alert_and_professional_review: { label: "Safety alert · sent for review", tone: "red" },
};

export const decisionMeta = (d: Decision) => DECISIONS[d] ?? { label: humanize(d), tone: "slate" as Tone };

export function formatDuration(seconds: number | null | undefined): string {
  if (!seconds || seconds <= 0) return "expired";
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  return h ? `${h} h ${m} min` : `${m} min`;
}
