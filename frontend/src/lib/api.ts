// Browser client for the Ward API. Requests go to the same origin (/api/*) and Next.js
// rewrites them to the FastAPI service, so the httpOnly session cookie is sent automatically.
import type {
  AuditEntry,
  DecisionBody,
  DecisionContext,
  DecisionResult,
  DecisionSetup,
  EscalationDetail,
  EscalationSummary,
  FeedbackResponse,
  FeedbackResult,
  GlucoseWindow,
  Health,
  Meal,
  MemoryView,
  Persona,
  RunDetail,
  RunSummary,
  Scenario,
  User,
} from "./types";

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
    /** Itemised problems, e.g. one per invalid cell of the decision matrix. */
    public readonly errors: string[] = [],
  ) {
    super(message);
    this.name = "ApiError";
  }
}

type Detail = string | { msg?: string }[] | { message?: string; errors?: string[] } | undefined;

function describe(detail: Detail, status: number): string {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail.length) return detail.map((d) => d.msg ?? "Invalid input").join("; ");
  if (detail && !Array.isArray(detail) && detail.message) return detail.message;
  return status >= 500 ? "The server had a problem. Please try again." : `Request failed (${status}).`;
}

const itemised = (detail: Detail): string[] =>
  detail && typeof detail === "object" && !Array.isArray(detail) && Array.isArray(detail.errors) ? detail.errors : [];

async function parse<T>(res: Response): Promise<T> {
  if (res.status === 204) return undefined as T;
  const isJson = res.headers.get("content-type")?.includes("application/json");
  const body = isJson ? await res.json().catch(() => null) : null;
  if (!res.ok) throw new ApiError(res.status, describe(body?.detail as Detail, res.status), itemised(body?.detail as Detail));
  return body as T;
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  let res: Response;
  try {
    res = await fetch(path, { credentials: "same-origin", ...init, headers: { Accept: "application/json", ...init.headers } });
  } catch (err) {
    if ((err as Error).name === "AbortError") throw err;
    throw new ApiError(0, "Cannot reach the Ward server. Check your connection.");
  }
  return parse<T>(res);
}

const json = (method: string, body?: unknown): RequestInit => ({
  method,
  headers: { "Content-Type": "application/json" },
  body: body === undefined ? undefined : JSON.stringify(body),
});

export const api = {
  login: (username: string, password: string) => request<User>("/api/auth/login", json("POST", { username, password })),
  logout: () => request<void>("/api/auth/logout", { method: "POST" }),
  me: () => request<User>("/api/auth/me"),
  health: () => request<Health>("/api/health"),

  persona: (signal?: AbortSignal) => request<Persona>("/api/persona", { signal }),
  scenarios: (signal?: AbortSignal) => request<Scenario[]>("/api/scenarios", { signal }),
  meals: (signal?: AbortSignal) => request<Meal[]>("/api/meals", { signal }),
  glucose: (end: string, hours: number, signal?: AbortSignal) =>
    request<GlucoseWindow>(`/api/glucose?${new URLSearchParams({ end, hours: String(hours) })}`, { signal }),

  createRun: (form: FormData) => request<RunDetail>("/api/ward/runs", { method: "POST", body: form }),
  runs: (limit = 20, signal?: AbortSignal) => request<RunSummary[]>(`/api/ward/runs?limit=${limit}`, { signal }),
  run: (id: number | string, signal?: AbortSignal) => request<RunDetail>(`/api/ward/runs/${id}`, { signal }),
  feedback: (recommendationId: number, response: FeedbackResponse, note?: string) =>
    request<FeedbackResult>(`/api/recommendations/${recommendationId}/feedback`, json("POST", { response, note: note || null })),

  memory: (signal?: AbortSignal) => request<MemoryView>("/api/memory", { signal }),
  forget: () => request<void>("/api/memory", { method: "DELETE" }),

  escalations: (status: "open" | "reviewed" | "all" = "all", signal?: AbortSignal) =>
    request<EscalationSummary[]>(`/api/clinician/escalations?status=${status}`, { signal }),
  escalation: (id: number | string, signal?: AbortSignal) => request<EscalationDetail>(`/api/clinician/escalations/${id}`, { signal }),
  reviewEscalation: (id: number) => request<EscalationSummary>(`/api/clinician/escalations/${id}/review`, { method: "POST" }),
  audit: (signal?: AbortSignal) => request<AuditEntry[]>("/api/clinician/audit?limit=100", { signal }),

  decisionSetup: (signal?: AbortSignal) => request<DecisionSetup>("/api/decision/setup", { signal }),
  decisionContext: (signal?: AbortSignal) => request<DecisionContext>("/api/decision/context", { signal }),
  analyzeDecision: (body: DecisionBody, signal?: AbortSignal) =>
    request<DecisionResult>("/api/decision/analyze", { ...json("POST", body), signal }),
  normalizeWeights: (weights: Record<string, number | null>) =>
    request<{ weights: Record<string, number> }>("/api/decision/normalize-weights", json("POST", { weights })),
  /** The current calculation as a file (CSV or full-precision JSON), computed by the server. */
  exportDecision: async (body: DecisionBody, format: "csv" | "json"): Promise<Blob> => {
    const res = await fetch(`/api/decision/export?format=${format}`, { credentials: "same-origin", ...json("POST", body) });
    if (!res.ok) await parse(res);
    return res.blob();
  },
};

export const photoUrl = (name: string) => `/api/photos/${encodeURIComponent(name)}`;
export const graphUrl = (runId: number) => `/api/ward/runs/${runId}/graph.png`;
export const escalationPdfUrl = (id: number) => `/api/clinician/escalations/${id}/pdf`;
