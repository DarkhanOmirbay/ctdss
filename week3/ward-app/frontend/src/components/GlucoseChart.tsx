"use client";

import clsx from "clsx";
import { useMemo } from "react";
import {
  CartesianGrid,
  ComposedChart,
  Line,
  ReferenceArea,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { fmtDateTime, fmtTime, humanize } from "@/lib/format";
import type { GlucoseWindow } from "@/lib/types";

const EVENT_COLORS: Record<string, string> = {
  low_glucose: "#c0392b",
  high_glucose: "#c0392b",
  possible_low_single_sensor: "#d97706",
  sensor_conflict: "#d97706",
  sensor_offset_low: "#94a3b8",
};

interface Row {
  ts: number;
  dexcom: number | null;
  libre: number | null;
  libre_cal: number | null;
}

function ChartTooltip({ active, payload }: { active?: boolean; payload?: { payload: Row }[] }) {
  if (!active || !payload?.length) return null;
  const row = payload[0].payload;
  const v = (n: number | null) => (n === null || n === undefined ? "—" : `${Math.round(n)} mg/dL`);
  return (
    <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs shadow-md">
      <p className="font-medium text-slate-900">{fmtDateTime(new Date(row.ts).toISOString())}</p>
      <p className="text-navy-700">Dexcom {v(row.dexcom)}</p>
      <p className="text-slate-500">Libre raw {v(row.libre)} · calibrated {v(row.libre_cal)}</p>
    </div>
  );
}

/** `height` is the chart's height; with `fill` it is the minimum and the chart grows to fill its parent. */
export function GlucoseChart({ data, marker, height = 300, fill = false }: {
  data: GlucoseWindow;
  marker?: string | null;
  height?: number;
  fill?: boolean;
}) {
  const rows: Row[] = useMemo(
    () => data.points.map((p) => ({ ts: new Date(p.t).getTime(), dexcom: p.dexcom, libre: p.libre, libre_cal: p.libre_cal })),
    [data.points],
  );
  const start = new Date(data.start).getTime();
  const end = new Date(data.end).getTime();
  const maxValue = rows.reduce((m, r) => Math.max(m, r.dexcom ?? 0, r.libre_cal ?? 0, r.libre ?? 0), 0);
  const yMax = Math.max(220, Math.ceil((maxValue + 20) / 20) * 20);
  const [low, high] = data.target;

  return (
    <div className={clsx(fill && "flex h-full flex-col")}>
      <div style={fill ? { minHeight: height } : { height }} className={clsx(fill && "flex-1")}
        role="img" aria-label={`Glucose from ${fmtDateTime(data.start)} to ${fmtDateTime(data.end)}`}>
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={rows} margin={{ top: 18, right: 12, bottom: 0, left: -12 }}>
            <CartesianGrid stroke="#e2e8f0" strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="ts" type="number" scale="time" domain={[start, end]} tickFormatter={(t) => fmtTime(t)}
              tick={{ fontSize: 11, fill: "#64748b" }} tickCount={7} />
            <YAxis domain={[40, yMax]} tick={{ fontSize: 11, fill: "#64748b" }} width={48} />
            <ReferenceArea y1={low} y2={high} fill="#2e7d32" fillOpacity={0.07} ifOverflow="extendDomain" />
            <ReferenceLine y={low} stroke="#c0392b" strokeDasharray="4 4" strokeWidth={1} />
            {data.events
              .filter((e) => EVENT_COLORS[e.type])
              .map((e, i) => (
                <ReferenceArea key={`${e.type}-${i}`} x1={Math.max(start, new Date(e.start).getTime())}
                  x2={Math.min(end, new Date(e.end).getTime() + 5 * 60_000)} fill={EVENT_COLORS[e.type]} fillOpacity={0.12} />
              ))}
            {data.meals.map((m) => (
              <ReferenceLine key={m.t} x={new Date(m.t).getTime()} stroke="#b45309" strokeWidth={1.5}
                label={{ value: `${m.meal_type}${m.carbs !== null ? ` · ${Math.round(m.carbs)} g` : ""}`, position: "insideTopLeft", fill: "#b45309", fontSize: 11 }} />
            ))}
            {marker && (
              <ReferenceLine x={new Date(marker).getTime()} stroke="#1f3a5f" strokeDasharray="6 4"
                // above the plot, so it never collides with a meal label inside it
                label={{ value: "now", position: "top", fill: "#1f3a5f", fontSize: 11 }} />
            )}
            <Line type="monotone" dataKey="libre" stroke="#94a3b8" strokeWidth={1.2} strokeDasharray="5 4" dot={false} isAnimationActive={false} />
            <Line type="monotone" dataKey="libre_cal" stroke="#1b7db5" strokeWidth={1.2} strokeDasharray="2 3" dot={false} isAnimationActive={false} />
            <Line type="monotone" dataKey="dexcom" stroke="#1f3a5f" strokeWidth={2.5} dot={false} isAnimationActive={false} />
            <Tooltip content={<ChartTooltip />} />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
      <ul className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-600">
        <li className="flex items-center gap-1.5"><span className="h-0.5 w-5 bg-navy-700" />Dexcom (primary)</li>
        <li className="flex items-center gap-1.5"><span className="h-0.5 w-5 border-t border-dashed border-slate-400" />Libre raw</li>
        <li className="flex items-center gap-1.5"><span className="h-0.5 w-5 border-t border-dotted border-module-perception" />Libre calibrated</li>
        <li className="flex items-center gap-1.5"><span className="h-3 w-5 rounded-sm bg-emerald-700/10" />Target {low}–{high}</li>
        {[...new Set(data.events.map((e) => e.type))].filter((t) => EVENT_COLORS[t]).map((t) => (
          <li key={t} className="flex items-center gap-1.5">
            <span className="h-3 w-5 rounded-sm" style={{ background: EVENT_COLORS[t], opacity: 0.25 }} />
            {humanize(t)}
          </li>
        ))}
      </ul>
    </div>
  );
}
