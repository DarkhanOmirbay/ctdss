import type { Frame } from "@/lib/types";

/** Value of one cell of an engine DataFrame, looked up by row ID and column name. */
export function cell(frame: Frame, row: string, column: string): number | string | null {
  const r = frame.index.indexOf(row);
  const c = frame.columns.indexOf(column);
  return r < 0 || c < 0 ? null : frame.data[r][c];
}

/** Rows of a DataFrame whose columns include named fields (e.g. the exclusion list). */
export function records(frame: Frame): Record<string, number | string | null>[] {
  return frame.data.map((row) => Object.fromEntries(frame.columns.map((c, i) => [c, row[i]])));
}

export const fmt = (v: number | string | null | undefined, digits = 4) =>
  typeof v === "number" ? v.toFixed(digits) : (v ?? "—");
