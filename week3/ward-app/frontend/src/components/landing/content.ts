// Text of the public landing page. Figures are taken from the engine (ward/config.py, attention.py,
// knowledge.py), the demo runs and the Hugging Face model cards; keep them in sync when those change.

export interface Module {
  name: string;
  title: string;
  dot: string; // background colour class of the module (same coding as the Assignment 2 diagram)
  text: string; // text colour class
  points: string[];
}

export const MODULES: Module[] = [
  {
    name: "Input",
    title: "Replays real data as if it were live",
    dot: "bg-module-input",
    text: "text-module-input",
    points: [
      "CGMacros participant 36: 12 days of Dexcom G6 and FreeStyle Libre Pro glucose, heart rate and METs, and 30 logged meals with photos and macronutrients.",
      "A replay clock reveals only what was recorded up to that moment, so no decision can use future data.",
      "From the dashboard: meal photo, voice note, typed text and sleep hours.",
    ],
  },
  {
    name: "Perception",
    title: "Turns raw signals into facts",
    dot: "bg-module-perception",
    text: "text-module-perception",
    points: [
      "Resamples to 5 minutes and fills only gaps of up to 15 minutes.",
      "Dexcom is the primary sensor; Libre is calibrated against it with a rolling 24-hour median offset, and the two must agree under a 20/20 rule.",
      "Data quality = completeness × (0.5 + 0.5 × sensor agreement).",
      "Meal response: baseline, peak, rise, time to peak, incremental AUC, minutes above 180 mg/dL, fastest rate of rise.",
      "Text and transcripts: rule-based entity extraction with negation (“no tortilla”); photos and voice go to the models below.",
    ],
  },
  {
    name: "Attention",
    title: "Decides what matters now",
    dot: "bg-module-attention",
    text: "text-module-attention",
    points: [
      "Meal importance from six weighted criteria: rise 0.30, peak 0.20, time above 180 0.15, deviation from this person's usual response 0.15, speed 0.10, sitting afterwards 0.10.",
      "Fixed safety priorities: a confirmed low scores 1.00, reported symptoms 0.90.",
      "Items scoring at least 0.4 are selected; below 0.6 confidence Ward asks for more data instead of advising.",
      "An Isolation Forest flags meal responses that are unusual for this person; readings explained by the sensor offset are filtered out.",
    ],
  },
  {
    name: "Memory",
    title: "Remembers the session and the person",
    dot: "bg-module-memory",
    text: "text-module-memory",
    points: [
      "Working memory: the last 3 hours of readings, the latest input, selected items, intermediate results, action history and the current recommendation. Kept in Redis, it expires after 3 hours.",
      "Long-term memory: profile, meal events, decisions, feedback and learned preferences in five PostgreSQL tables.",
      "A dismissed suggestion with a reason (“I'm at work”) becomes a stored barrier that changes the next decision.",
    ],
  },
  {
    name: "Knowledge",
    title: "Reasons with explicit knowledge",
    dot: "bg-module-knowledge",
    text: "text-module-knowledge",
    points: [
      "A knowledge graph of 74 concepts and 86 links that also holds the person, their condition and the barriers they report: 10 entity types, 12 relation types.",
      "11 forward-chaining if–then rules (R1–R11), from hypoglycaemia safety to personal evidence.",
      "Candidate actions are ranked by Score(a) = Relevance(a) + PreferenceFit(a) − RiskPenalty(a).",
    ],
  },
  {
    name: "Output",
    title: "Acts safely, and explains",
    dot: "bg-module-output",
    text: "text-module-output",
    points: [
      "A coaching message with its reason, a request for more data (such as a fingerstick check), or a safety alert.",
      "Safety alerts pause coaching and open an escalation with a PDF summary for a clinician.",
      "Every result shows its trace: what was perceived, selected and remembered, and which rules fired.",
      "Ward never gives medication or insulin advice.",
    ],
  },
];

export interface Model {
  task: string;
  name: string;
  href?: string;
  facts: string[];
  use: string;
  meta: string[];
}

export const NEURAL_MODELS: Model[] = [
  {
    task: "Meal photo recognition",
    name: "nateraw/food",
    href: "https://huggingface.co/nateraw/food",
    facts: [
      "Vision Transformer (ViT-Base/16, about 86 M parameters) fine-tuned from google/vit-base-patch16-224-in21k on Food-101: 101 dish classes.",
      "89.1 % accuracy on the Food-101 evaluation set, as reported on its model card.",
    ],
    use: "Ward keeps the top three labels. A label counts when its confidence is at least 0.5 and is mapped onto the knowledge graph (breakfast_burrito → burrito). A food the person says they did not eat overrides the photo.",
    meta: ["Apache-2.0", "~344 MB", "image classification"],
  },
  {
    task: "Voice note transcription",
    name: "openai/whisper-tiny.en",
    href: "https://huggingface.co/openai/whisper-tiny.en",
    facts: [
      "Whisper tiny, English-only: an encoder–decoder Transformer with 39 M parameters, trained on 680,000 hours of weakly supervised speech.",
      "8.4 % word error rate on LibriSpeech test-clean, as reported on its model card.",
    ],
    use: "Notes recorded in the browser or uploaded are converted with ffmpeg to 16 kHz mono and transcribed. The transcript goes through the same entity extraction as typed text, and the recording is never stored.",
    meta: ["Apache-2.0", "~151 MB", "speech recognition"],
  },
];

export const METHODS: Model[] = [
  {
    task: "Anomaly detection",
    name: "Isolation Forest (scikit-learn)",
    facts: ["200 trees, contamination 0.15, fixed seed."],
    use: "Trained on this person's meal responses (carbohydrates, rise, peak, incremental AUC, timing, activity). An unusual response adds a reason in Attention.",
    meta: [],
  },
  {
    task: "Language understanding",
    name: "Rule-based NLP",
    facts: ["Tokenising, singular forms, longest-match lexicon of foods, symptoms and activities; negation within three words."],
    use: "Chosen over a trained model because the vocabulary is small and every match has to be explainable. Barrier phrases such as “at work” become preferences.",
    meta: [],
  },
  {
    task: "Reasoning",
    name: "Knowledge graph + forward chaining (NetworkX)",
    facts: ["Deterministic: the same facts always fire the same rules."],
    use: "Fired rules and graph paths are recorded, so every decision comes with the path that explains it.",
    meta: [],
  },
];

export interface Requirement {
  brief: string; // wording from the assignment brief
  how: string;
  where?: { label: string; href: string };
}

export interface RequirementGroup {
  module: string;
  weight: string; // share of the grade, as in the brief
  dot: string;
  items: Requirement[];
}

const SEE_ANALYSIS = { label: "Run an analysis", href: "/dashboard" };

export const REQUIREMENTS: RequirementGroup[] = [
  {
    module: "Perception",
    weight: "15 %",
    dot: "bg-module-perception",
    items: [
      { brief: "Load or collect a dataset", how: "CGMacros participant 36 from PhysioNet, replayed in time order.", where: { label: "Glucose chart", href: "/dashboard" } },
      { brief: "Perform initial data processing", how: "5-minute resampling, short-gap interpolation, Libre calibrated against Dexcom, 20/20 agreement check and a data-quality score." },
      { brief: "Extract features, objects, entities or signals", how: "Meal-response features, food, symptom and activity entities with negation, photo labels, the voice transcript, and low, high and sensor-conflict events." },
      { brief: "Display the module's output", how: "The Perception tab of every analysis.", where: SEE_ANALYSIS },
      { brief: "Justify the chosen processing method", how: "The two sensors differ by a stable offset, so Libre is calibrated rather than averaged in; text uses rules because the vocabulary is small and must be explainable; photos and speech use pretrained models because there is no labelled training data." },
    ],
  },
  {
    module: "Attention",
    weight: "20 %",
    dot: "bg-module-attention",
    items: [
      { brief: "Demonstrate the criterion used to identify important information", how: "A weighted importance score with six criteria, fixed safety priorities, a selection threshold of 0.4, a confidence gate of 0.6 and an Isolation Forest." },
      { brief: "Output the ranking, importance assessment or selection", how: "The Attention tab lists every item with its score, selected or filtered out.", where: SEE_ANALYSIS },
      { brief: "Explain why the selected elements are relevant", how: "Each item lists its reasons, e.g. “rise +82 mg/dL (spike threshold 50) → +0.24”." },
      { brief: "Compare a high and a low example", how: "E1 lunch scores 0.91 and is selected, so Ward coaches; E2 lunch scores 0.11 and is not, so no action. In E4 a confirmed low scores 1.00, while a Libre-only low explained by the sensor offset scores 0.10." },
    ],
  },
  {
    module: "Memory",
    weight: "20 %",
    dot: "bg-module-memory",
    items: [
      { brief: "Short-term memory with Python structures", how: "A ShortTermMemory class: a deque of the last 36 readings, lists for action history and selected items, dicts for the latest input and intermediate results. It is kept in Redis for 3 hours." },
      { brief: "Long-term memory in a database", how: "PostgreSQL through SQLAlchemy (SQLite in the notebook), in five tables: profile, meal_events, recommendations, feedback and preferences.", where: { label: "Memory page", href: "/memory" } },
      { brief: "At least one write and one retrieval", how: "Writes meal events, decisions and feedback; retrieves similar meals, meals with a stable response, barriers and earlier feedback." },
      { brief: "Show stored information changing a later decision", how: "In E1 the walk is dismissed (“I'm at work”) and the barrier is stored. In E3 Ward suggests the salad bowl that worked on 5 April instead of a walk." },
      { brief: "Data that needs consent, and a protection measure", how: "Raw photos are kept only with consent and voice recordings are never stored. E-mail addresses and phone numbers are removed from notes, and “Forget everything” erases memory, photos and history." },
    ],
  },
  {
    module: "Knowledge representation",
    weight: "20 %",
    dot: "bg-module-knowledge",
    items: [
      { brief: "At least three entities or concepts", how: "74 concepts across Dish, Food, Food group, Nutrient, Glucose state, Symptom, Action, Barrier, Condition and Person." },
      { brief: "Relationships between entities", how: "12 relation types, e.g. burrito —has_component→ flour tortilla —belongs_to→ refined starch —rich_in→ fast carbohydrate —raises_risk_of→ post-meal spike." },
      { brief: "At least three rules, queries or inference mechanisms", how: "11 forward-chaining rules (R1–R11) plus graph queries: contributors, alternatives, actions that reduce a state, blocked actions." },
      { brief: "Show how the knowledge produces a result", how: "Fired rules produce candidate actions ranked by Score(a); the top action becomes the advice." },
      { brief: "Visualise the knowledge structure", how: "The Knowledge tab draws the graph with the decision path highlighted.", where: SEE_ANALYSIS },
    ],
  },
  {
    module: "Integration, demonstration and code",
    weight: "15 % + 10 %",
    dot: "bg-navy-700",
    items: [
      { brief: "Input → Perception → Attention → Memory → Knowledge Representation → Output in one scenario", how: "Every analysis runs the whole cycle and shows a six-step trace above the result." },
      { brief: "At least three examples, each showing the six items", how: "Five demo situations, E1–E5, below." },
      { brief: "Code correctness and reproducibility", how: "One-command Docker Compose stack, automated tests for the engine, API and browser flows; demo runs start from an empty memory and give the same results." },
      { brief: "Source code, technical report and a 5–7 slide presentation", how: "Python engine with an executed Jupyter notebook, this web app, a technical report (PDF) and a 7-slide deck." },
    ],
  },
];

/** Grading weights from the assignment brief. */
export const WEIGHTS: { label: string; weight: number; bar: string }[] = [
  { label: "Code correctness and reproducibility", weight: 15, bar: "bg-slate-500" },
  { label: "Perception", weight: 15, bar: "bg-module-perception" },
  { label: "Attention", weight: 20, bar: "bg-module-attention/55" }, // same hue as Perception, lighter
  { label: "Memory", weight: 20, bar: "bg-module-memory" },
  { label: "Knowledge representation", weight: 20, bar: "bg-module-knowledge" },
  { label: "Integration, demonstration, documentation, contributions", weight: 10, bar: "bg-navy-700" },
];

export const SCENARIOS: { id: string; title: string; input: string; result: string; tone: "green" | "slate" | "red" | "amber" }[] = [
  { id: "E1", title: "High-carb lunch, then a sedentary afternoon", input: "93 g-carb burrito, +119 mg/dL, sitting afterwards", result: "Suggests a 10–15 minute walk. The person dismisses it: “I'm at work”.", tone: "green" },
  { id: "E2", title: "Balanced lunch with a flat glucose response", input: "Salad bowl without rice or tortilla, −14 mg/dL", result: "Nothing to act on, so no action.", tone: "slate" },
  { id: "E3", title: "Repeat high-carb lunch: memory changes the advice", input: "Burrito again, +82 mg/dL, with a voice note and photo", result: "Walking is blocked and the salad bowl worked, so it suggests the salad bowl.", tone: "green" },
  { id: "E4", title: "Night-time low confirmed by both sensors", input: "Both sensors below 70 mg/dL, “sweaty and shaky”", result: "Safety message, coaching paused, escalation with a PDF summary for a clinician.", tone: "red" },
  { id: "E5", title: "Primary sensor offline: unverified low reading", input: "Dexcom offline, backup sensor reads 59 mg/dL", result: "Cannot confirm a low, so it asks for a fingerstick check.", tone: "amber" },
];

// --- Assignment 4: multi-criteria DSS (Decision Lab). Values match engine/data/mcdm and the engine's results. ---

export const A4_FORMALISATION: [string, string][] = [
  ["Decision", "Which routine coaching action to suggest after a high-carbohydrate meal"],
  ["Decision maker", "The user; Ward ranks the options and the final choice stays with the person"],
  ["Goal", "Balance context relevance, preference fit and supporting information against extra time and effort"],
  ["Problem type", "Semi-structured: people supply context, ratings and preferences; algorithms compute the ranks"],
  ["DSS type", "Model-driven (WSM and TOPSIS), with knowledge-driven eligibility checks from Ward"],
  ["Constraints", "Only a routine (coaching) situation is ranked. Infeasible, unavailable or ruled-out actions and an optional time limit remove options before normalisation"],
];

export const A4_CRITERIA: { label: string; type: "benefit" | "cost"; unit: string; weight: number }[] = [
  { label: "Context relevance", type: "benefit", unit: "points 0–10", weight: 0.3 },
  { label: "Preference fit", type: "benefit", unit: "points 0–10", weight: 0.25 },
  { label: "Supporting information", type: "benefit", unit: "points 0–10", weight: 0.2 },
  { label: "Additional time", type: "cost", unit: "minutes", weight: 0.15 },
  { label: "Practical effort", type: "cost", unit: "points 0–10", weight: 0.1 },
];

export const A4_MATRIX: { id: string; label: string; values: number[]; consequence: string; wsm: number; wsmRank: number; topsis: number; topsisRank: number }[] = [
  { id: "A1", label: "Post-meal walk", values: [9, 6, 7, 15, 6], consequence: "uses time and needs mobility", wsm: 0.4958, wsmRank: 3, topsis: 0.3093, topsisRank: 5 },
  { id: "A2", label: "Alternative meal", values: [8, 9, 8, 10, 5], consequence: "needs ingredients or preparation", wsm: 0.7236, wsmRank: 1, topsis: 0.514, topsisRank: 4 },
  { id: "A3", label: "Meal order", values: [7, 7, 5, 2, 2], consequence: "needs separable components", wsm: 0.4443, wsmRank: 5, topsis: 0.6543, topsisRank: 2 },
  { id: "A4", label: "Starch portion", values: [8, 5, 6, 1, 4], consequence: "may reduce satisfaction", wsm: 0.4567, wsmRank: 4, topsis: 0.6126, topsisRank: 3 },
  { id: "A5", label: "Water instead of a sugary drink", values: [6, 8, 6, 1, 1], consequence: "needs a planned sugary drink", wsm: 0.5042, wsmRank: 2, topsis: 0.6907, topsisRank: 1 },
];

export const A4_PIPELINE: Requirement[] = [
  { brief: "Input: alternatives, criteria, values, benefit/cost, weights (pandas)", how: "The matrix, criteria metadata and weights are pandas DataFrames, all editable in the Decision Lab.", where: { label: "Decision Lab", href: "/decision" } },
  { brief: "Data validation", how: "Missing or non-numeric values, out-of-range values, unknown or missing criteria and weights that don't sum to 1 are reported per cell; nothing is imputed or silently repaired." },
  { brief: "Normalisation (benefit vs cost), shown separately", how: "Min–max for WSM: (x−min)/(max−min) for benefits, (max−x)/(max−min) for costs. Vector normalisation for TOPSIS. Both matrices are shown." },
  { brief: "Weighted Sum Model and its ranking", how: "Weighted utilities summed per alternative, then ranked with competition ties (1, 1, 3)." },
  { brief: "TOPSIS in 7 steps", how: "Normalise, weight, ideal best, ideal worst, distances D+ and D−, closeness C = D−/(D+ + D−), ranking. Every step is a table in the app." },
  { brief: "Compare the methods", how: "Side-by-side ranks with the rank difference, whether the winner is the same, and why the methods can disagree." },
  { brief: "At least 2 visualisations", how: "Bar charts of WSM and TOPSIS scores and a heatmap of the normalised matrix." },
  { brief: "Interface: change the weights and recalculate", how: "Every edit recalculates on the server, with weight presets, explicit weight normalisation, constraints and CSV/JSON export." },
];
