// Types mirroring the Ward API payloads (backend/app/services/serialize.py).

export type Role = "patient" | "clinician";

export interface User {
  id: number;
  username: string;
  role: Role;
  display_name: string;
  patient_id: string | null;
}

export interface Persona {
  user_id: string;
  participant: number;
  age: number;
  sex: string;
  bmi: number;
  hba1c: number;
  fasting_glucose: number;
  condition: string;
  recording: { start: string; end: string };
}

export interface Scenario {
  id: string;
  title: string;
  analysis_time: string;
  meal_time: string | null;
  text: string | null;
  sleep_hours: number | null;
  photo: string | null;
  voice: boolean;
  suggested_feedback: { response: FeedbackResponse; note: string } | null;
}

export interface Meal {
  time: string;
  meal_type: string;
  calories: number | null;
  carbs: number | null;
  protein: number | null;
  fat: number | null;
  fiber: number | null;
  photo: string | null;
}

export interface GlucosePoint {
  t: string;
  dexcom: number | null;
  libre: number | null;
  libre_cal: number | null;
  glucose: number | null;
  source: string;
}

export interface SignalEvent {
  type: string;
  start: string;
  end: string;
  minutes: number;
  [key: string]: unknown;
}

export interface GlucoseWindow {
  start: string;
  end: string;
  points: GlucosePoint[];
  meals: { t: string; meal_type: string; carbs: number | null; photo: string | null }[];
  events: SignalEvent[];
  target: [number, number];
}

export type Decision =
  | "coaching"
  | "no_action"
  | "request_more_data"
  | "request_fingerstick_check"
  | "safety_alert_and_professional_review";

export type Gate = "pass" | "needs confirmation" | "ignored";

export interface RankingItem {
  rank: number;
  item: string;
  category: string;
  score: number;
  confidence: number;
  reasons: string[];
  selected: boolean;
  gate: Gate;
}

export interface ActionScore {
  action: string;
  label: string;
  relevance: number;
  preference_fit: number;
  risk_penalty: number;
  score: number;
}

export interface FiredRule {
  rule: string;
  name: string;
  because: string;
}

export interface TextEntity {
  text: string;
  type: "food" | "symptom" | "activity";
  concept: string;
  negated: boolean;
}

export interface MealPerception {
  time: string;
  meal_type: string;
  calories: number | null;
  carbs: number | null;
  protein: number | null;
  fat: number | null;
  fiber: number | null;
  amount_pct: number | null;
  issues: string[];
  plausible: boolean;
  photo: string | null;
  response: {
    complete: boolean;
    baseline?: number;
    peak?: number;
    delta?: number;
    time_to_peak_min?: number;
    iauc?: number;
    minutes_above_180?: number;
  };
  activity: { level: string; mean_mets: number | null; active_minutes: number; mean_hr: number | null };
  foods: { foods: Record<string, string[]>; excluded: string[]; confidence: string; note: string | null };
}

export interface RunPayload {
  scenario: {
    id: string;
    title: string;
    analysis_time: string;
    meal_time: string | null;
    text: string | null;
    photo: string | null;
    voice: string | null;
    sleep_hours: number | null;
  };
  trace: { step: string; detail: string }[];
  perception: {
    window: { start: string; end: string };
    quality: {
      score: number;
      completeness: number;
      agreement: number | null;
      sensor_offset: number | null;
      n_readings: number;
      flags: string[];
    };
    glucose: { current: number | null; roc?: number | null; trend?: string; tir_pct?: number; mean?: number };
    activity: { level: string; mean_mets: number | null };
    meal: MealPerception | null;
    text: { entities: TextEntity[]; foods: string[]; negated_foods: string[]; symptoms: string[] } | null;
    voice: { text: string; method: string; foods: string[]; activities: string[] } | null;
    photo: {
      available: boolean;
      label?: string;
      confidence?: number;
      top_k?: [string, number][];
      confident?: boolean;
      concept?: string | null;
      reason?: string;
    } | null;
    events: SignalEvent[];
    state: Record<string, unknown>;
  };
  attention: {
    ranking: RankingItem[];
    focus: Pick<RankingItem, "item" | "category" | "score" | "confidence" | "gate" | "reasons"> | null;
    meal_score: { score: number; parts: Record<string, number>; reasons: string[] } | null;
  };
  memory: {
    working: Record<string, unknown>;
    retrieved: {
      preferences: Record<string, string>;
      action_feedback: Record<string, Record<string, number>>;
      last_recommendation: Record<string, unknown> | null;
      similar_meals?: StoredMeal[];
      stable_meals?: StoredMeal[];
    };
    written: string[];
  };
  knowledge: {
    fired: FiredRule[];
    ranking: ActionScore[];
    state: string | null;
    contributors: string[];
    evidence: { alternative: string; meal_time: string; rise: number } | null;
    barriers: string[];
  };
  output: {
    decision: Decision;
    action: string | null;
    message: string;
    explanation: { trigger: string; rules: string[]; confidence: string };
    clinician_summary: Record<string, string> | null;
    recommendation_id: number;
  };
}

export interface StoredMeal {
  meal_time: string;
  meal_type: string;
  carbs: number | null;
  foods: string[];
  rise: number | null;
  peak: number | null;
  activity: string | null;
  source: string;
}

export interface RunDetail {
  id: number;
  created_at: string;
  escalation_id: number | null;
  payload: RunPayload;
}

export type FeedbackResponse = "accepted" | "dismissed" | "completed";

export interface RunSummary {
  id: number;
  created_at: string;
  scenario_id: string;
  analysis_time: string;
  decision: Decision;
  action: string | null;
  recommendation_id: number | null;
  message: string;
  status: string | null;
  escalation_id: number | null;
}

export interface FeedbackResult {
  recommendation_id: number;
  status: FeedbackResponse;
  barriers: string[];
  context: string;
}

export interface MemoryView {
  working: {
    readings_kept: string;
    window: string | null;
    latest_input: Record<string, unknown> | null;
    selected_items: string[];
    intermediate: Record<string, unknown>;
    recommendation: Record<string, unknown> | null;
    action_history: string[];
    expires_in_seconds: number | null;
  };
  long_term: {
    counts: Record<string, number>;
    preferences: Record<string, string>;
    action_feedback: Record<string, Record<string, number>>;
    meals: (StoredMeal & { id: number; importance: number | null })[];
    recommendations: { id: number; created_at: string; scenario: string; decision: string; action: string | null; status: string }[];
    feedback: { id: number; recommendation_id: number; created_at: string; response: string; note: string | null }[];
  };
}

export interface EscalationSummary {
  id: number;
  run_id: number;
  patient_id: string;
  reason: string;
  status: "open" | "reviewed";
  created_at: string;
  reviewed_at: string | null;
  analysis_time: string;
}

export interface EscalationDetail extends EscalationSummary {
  summary: Record<string, string>;
  message: string;
  explanation: { trigger: string; rules: string[]; confidence: string };
  window: { start: string; end: string };
}

export interface AuditEntry {
  id: number;
  created_at: string;
  username: string | null;
  action: string;
  target: string | null;
  detail: Record<string, unknown> | null;
}

export interface Health {
  status: "ok" | "degraded";
  database: string;
  redis: string;
  models: string;
  version: string;
}
