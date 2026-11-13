# Ward 2.0 — a cognitive lifestyle coach for type 2 diabetes with a decision-support module

**Team:** Darkhan Omirbay · Yerzen Arman · Beknur Yerzhanov
**Final project:** Cognitive System with a DSS Element

Ward reads a person's continuous glucose monitor (CGM), activity and meal log and runs one full cognitive cycle:
**Perception → Attention → Memory → Reasoning → Decision-making → Action → Learning**. After a meal that raised
glucose, its decision-support module (DSS) ranks what the person could change next time. Ward recommends; **the
person decides**. Everything runs locally. No large language model is used.

---

## 1. Run it

Requirements: **Python 3.11 or newer** (tested on 3.11, 3.12, 3.13 and 3.14.0; see
[`docs/reproducibility.md`](docs/reproducibility.md)).

**Avoid Python 3.14.1:** a bug in that release breaks the networkx library, and the app then shows a message
asking for another version. Internet is needed only for `pip install`; the app itself works offline. All data is
in `data/`.

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Then open **http://localhost:8501**. The app runs headless (`.streamlit/config.toml`), so the browser does not
open by itself and Streamlit never stops to ask for an e-mail address on first run. It uses the dark theme; set
`base = "light"` in the same file for the light one, and the app's own colours and figures follow.

### Demo path (about 2 minutes)

1. Sidebar: **Load demo**, then **▶ Run cognitive cycle**. Scenario E1 (a high-carbohydrate lunch, then a
   sedentary afternoon) passes through all seven stages. The stepper at the top shows each stage's output.
2. Tab **5 · Decision-making** shows Ward's own proposal and, below it, the DSS:
   - move a weight slider: the ranking, recommendation and explanation change immediately;
   - try a what-if constraint, the sensitivity chart and the Monte Carlo robustness check.
3. **✅ Confirm my decision**. Tab **6 · Action** then shows the message, the PDF report, the outbox notification
   (.json/.eml) and the calendar reminder (.ics).
4. Tab **7 · Learning**: **Send feedback** (prefilled: *dismissed*, "…I can't walk after lunch, I'm at work").
   Select **E3** and press **▶ Run**:
   - the walk is now blocked by the stored barrier;
   - the personal glucose model has learned from more meals;
   - Ward recommends beans instead of white rice, a swap that kept this person's glucose stable before.
5. **E4** and **E5** show the safety gate: a confirmed night-time low escalates to the care team, and an
   unverified low asks for a fingerstick check. The lifestyle DSS is paused in both.

**Your own data:**
- **Any logged meal**: pick any of the 30 recorded meals.
- **Own data**: type a meal, upload a meal photo or a voice note, or upload a whole CGM file in the template
  format (`data/templates/cgm_template.csv`; a sample is `data/templates/sample_upload_two_days.csv`).
- Sliders for the spike, stable and attention thresholds, the six DSS weights, the AHP judgements, the time and
  effort ratings and the what-if constraints all react without a restart.
- **Forget memory** deletes the long-term memory.

### Tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q        # 40 tests, about 25 s
```

The tests cover every stage, the end-to-end cycle, all five scenarios, ≥ 3 DSS alternatives and the Lecture 7
example (exact numbers). They also check that memory and learning change the advice, and they drive the Streamlit
UI headlessly with `AppTest`.

### Optional: photo and voice models

```bash
pip install -r requirements-ml.txt
```

This adds PyTorch and Hugging Face Transformers, about 1 GB including the models, which download on first use:
- a Vision Transformer fine-tuned on Food-101 (`nateraw/food`) recognises the meal photo;
- Whisper tiny (`openai/whisper-tiny.en`) transcribes the voice note.

Without them the sidebar toggle is disabled. Ward then uses the meal text and the voice note's transcript file,
and everything else is unchanged.

---

## 2. Problem, user and decision

- **User:** an adult with type 2 diabetes who is not on insulin and wears a CGM.
- **Problem:** large glucose rises after meals are common and modifiable, but advice that ignores the person's
  own data and constraints is not followed.
- **Decision:** after a meal that raised glucose, which change to make next time:
  - an easy 20-minute walk after the meal;
  - swap the refined starch for a healthier alternative;
  - eat vegetables and protein first, starch last;
  - a smaller starch portion;
  - water instead of a sugary drink;
  - or keep the routine.
- **Safety first:** lows are never coached. A confirmed low escalates to professional review; an unverified low
  asks for a fingerstick check. Ward gives no medication or insulin advice.

## 3. The cognitive cycle: one pipeline, seven modules

`WardSystem.run(raw)` in `ward/pipeline.py` passes one scenario through all seven stages. Each stage's result is
the next stage's input, and each result object keeps a reference to its upstream result.

```
perceive(raw) → attend(perception) → remember(attention) → reason(memory) → decide(reasoning, state)
              → act(decision) → learn(action)        # learned parameters are stored in Memory for the next cycle
```

| # | Function | Module · entry point | Input → output | Method (library) | Used next by | UI |
|---|---|---|---|---|---|---|
| 1 | Perception | `ward/perception.py` · `perceive` | `RawInput` → `PerceptionResult` | CGM cleaning: two sensors, 5-min resampling, gaps ≤ 15 min interpolated, backup sensor calibrated by a rolling 24-h median offset, agreement check, quality score. Meal-response features: baseline, peak, rise, minutes > 180, time to peak, iAUC, rate of rise, post-meal METs. Rule-based NLP with negation; optional ViT and Whisper (pandas, numpy, transformers) | Attention | tab 1 |
| 2 | Attention | `ward/attention.py` · `attend` | `PerceptionResult` → `AttentionResult` | Importance score from named weighted parts; novelty via IsolationForest and a robust z-score against the person's usual response; fixed safety priorities; threshold filter; confidence gate (scikit-learn) | Memory retrieves for the focus; Reasoning reads only selected items | tab 2 |
| 3 | Memory | `ward/memory.py` · `remember` | `AttentionResult` → `MemoryResult` | Working memory: last 3 h of readings and the session log. Long-term memory: SQLite tables for meals, recommendations, decisions, feedback, preferences/barriers, learned parameters and the learning log. Similarity and stable-meal retrieval (SQLAlchemy) | Reasoning (constraints, evidence), Learning (training data) | tab 3 |
| 4 | Reasoning | `ward/reasoning.py` · `reason` | `MemoryResult` → `ReasoningResult` | Forward chaining over 12 IF–THEN rules (R1–R12) and a typed knowledge graph of 74 nodes and 86 edges; every fired rule is shown in order (networkx) | Decision-making: state, alternatives, constraints, evidence, risk | tab 4 |
| 5 | Decision-making | `ward/decision.py` · `decide` | `ReasoningResult` + learned state → `DecisionResult` | Safety gate, then the DSS matrix ranked by WSM with Ward's policy weights. This is the system's own choice (numpy) | Action; DSS panel | tab 5 |
| 6 | Action | `ward/action.py` · `act` | `DecisionResult` (+ the human's choice) → `ActionResult` | Coaching message, PDF report, database records, outbox notification (.json + .eml), calendar reminder (.ics); clinician PDF and e-mail for safety cases (matplotlib, email, iCalendar) | Learning | tab 6 |
| 7 | Learning | `ward/learning.py` · `learn`, `learn_from_feedback`, `learn_from_choice` | `ActionResult` (+ feedback) → `LearningResult` | Personal glucose-rise ridge regression refitted every cycle, with signs constrained by the knowledge graph. Beta–Bernoulli acceptance per action and meal type. Policy-weight update when the human overrides Ward (scikit-learn) | The next cycle's Decision-making (criteria and weights) | tab 7 |

The DSS lives in `ward/dss/`:
- `criteria.py` builds alternatives × criteria from the cycle;
- `mcda.py` holds WSM, TOPSIS, AHP, sensitivity and Monte Carlo;
- `explain.py` writes the explanation.

The UI is `app.py` (Streamlit only). The quality evaluation is `ward/evaluation.py`.

## 4. The DSS element

**Chain:** data (Perception, Memory) → models (personal rise model, rules, Beta acceptance) → alternatives
(Reasoning R8) → criteria → recommendation (WSM) → **decision: the person**.

- **Alternatives:** up to six, including the status quo "keep routine".
  - An alternative blocked by a stored barrier (rule R9), e.g. "no walking after lunch at work", stays visible
    with the reason.
  - A what-if checkbox can lift the block.
- **Criteria:**

  | Criterion | Type | Where the value comes from |
  |---|---|---|
  | Expected glucose reduction (mg/dL) | benefit ↑ | Learning: personal rise model + nutrient table + knowledge-graph alternatives; food order uses a literature prior (Shukla et al. 2015) |
  | Acceptance likelihood (0–1) | benefit ↑ | Learning: Beta posterior from the person's feedback |
  | Personal evidence (0–1) | benefit ↑ | Memory → Reasoning R10: earlier stable meals that contain the change |
  | Extra time (min) | cost ↓ | action catalogue (editable in the UI) |
  | Effort (0–10) | cost ↓ | action catalogue rating (editable in the UI) |
  | Safety risk (0–1) | cost ↓ | Reasoning R11: walking while glucose is low and falling |

- **Weights:** six sliders and four presets (Policy, Effect, Easy, Equal). An AHP helper takes pairwise judgements
  and reports the consistency ratio; it can apply the weights only when CR ≤ 0.10.
- **Model:** the weighted sum model (WSM) with min–max normalisation. Several criteria are exactly 0 (time, risk,
  keep-routine benefit), where the lecture's ratio normalisation (min/x) is undefined. Checks:
  - TOPSIS is computed as a cross-check, and disagreement is flagged;
  - Monte Carlo (2 000 draws) gives each alternative's probability of ranking first under the uncertainty of
    the expected reduction and the acceptance;
  - leader-change thresholds are exact line intersections, as in Lecture 7.
- **Output:**
  - the ranking table and a chart;
  - one recommendation card with a generated sentence;
  - each criterion's contribution (weight × utility);
  - how the winner gains or loses against the runners-up.
- **The human decides:** the person picks any alternative and confirms it. Action executes that choice as a
  separate record (`decided_by = user`). If it differs from Ward's proposal, Learning moves Ward's policy
  weights towards the criteria on which the chosen alternative was better.

## 5. Learning

1. **Personal rise model.** A ridge regression predicts this person's post-meal rise from carbohydrate, fibre,
   protein, activity after the meal and breakfast.
   - It is refitted after every cycle on all stored meals and needs at least 8.
   - Coefficient signs follow the knowledge graph, e.g. carbohydrate cannot lower glucose.
   - It is evaluated with leave-one-out error against "predict the mean".
2. **Acceptance.** Beta(a, b) per action and meal type: accepted → a + 1, dismissed → b + 1.
3. **Policy.** A human override moves Ward's own weights; agreement leaves them unchanged.

All three are stored in long-term memory and change the next decision. Tab 7 shows the parameters before and
after, the same meal re-ranked with an older model version, and the error curve as meals accumulate.

## 6. Results

The Results tab recomputes these numbers on a fresh temporary memory (`ward/evaluation.py`).

| Check | Result |
|---|---|
| Scenario suite E1–E5 (expected decision) | **5 / 5** |
| Personal rise model, one-step-ahead (each meal predicted only from earlier meals) | mean absolute error **29.0 mg/dL** vs 57.9 for predicting the mean (21 predictions) |
| Final rise model, leave-one-out (29 meals) | 28.4 vs 56.2 mg/dL |
| Lecture 7 supplier example | **6 / 6** match: WSM D 0.9035; TOPSIS D 0.7100; AHP weight 0.455, CR 0.004; threshold 40.16 % |
| WSM–TOPSIS top-1 agreement, 1 000 random weight vectors | E1 90 %, E3 83 % |
| Monte Carlo P(best), E3 | swap 0.44, keep routine 0.31, smaller portion 0.14, food order 0.11 |
| Learning effect | E3 with the model as it was at E1: keep routine; with the learned model: swap the starch |
| Memory effect | E3 without long-term memory: walk allowed, no personal evidence, a different swap plan |
| Speed | full cycle 0.2–0.6 s on a laptop (the upper value when Action writes the PDF and files) |

## 7. Data

- **CGMacros:**
  - Article: Das, A., Kerr, D., Glantz, N., Bevier, W., Santiago, R., Gutierrez-Osuna, R., & Mortazavi, B. J.
    (2025). CGMacros: A pilot scientific dataset for personalized nutrition and diet monitoring.
    *Scientific Data, 12*, 1557.
  - Dataset: Gutierrez-Osuna, R., Kerr, D., Mortazavi, B., & Das, A. (2025). *CGMacros* (version 1.0.0).
    PhysioNet. https://doi.org/10.13026/3z8q-x658.
  - Licence: **CC BY-NC-SA 4.0**, non-commercial use with attribution.
  - Included: participant 36 only; 17 115 rows from 29 March to 10 April 2022 (Dexcom and Libre CGM, heart rate,
    METs); 30 logged meals; 59 photos resized to 768 px. Dates are shifted by the dataset authors.
- **Written by the team:**
  - the scenario texts, sleep hours and feedback notes, matched to the photographed meals;
  - the nutrient table (approximate USDA-style portions);
  - the action time and effort ratings (illustrative and editable in the UI).
- **Synthetic:** the E3 voice note was synthesised with text-to-speech from its transcript.
- **Literature prior:** food order removes 10–40 % of the rise (likely 25 %). Shukla et al. (2015), *Diabetes Care
  38*:e98, report 29/37/17 % lower glucose at 30/60/120 min (n = 11).

## 8. Limitations and ethics

- **n = 1:** one participant and about 30 meals. The rise model is associational, not causal; the walking effect
  is estimated from observed activity.
- **Replay:** recorded data cannot react to the advice. The demo feedback is scripted.
- **Judgement inputs:** the effort and time ratings are our judgement (editable), and the food-order effect is a
  small-study prior.
- **Bias:**
  - one person;
  - an English food lexicon;
  - the photo model was trained on restaurant dishes (Food-101).
- **Not a medical device:**
  - no medication or insulin advice;
  - safety rules run first;
  - a confirmed low escalates to a professional.
- **Privacy:**
  - local SQLite only;
  - **Forget memory** deletes everything;
  - photo paths are stored only with consent;
  - e-mail addresses and phone numbers are removed from notes.
- **Human responsibility:** Ward recommends and the person decides. Who decided is recorded with every action.

## 9. Project structure

```
app.py                  Streamlit UI (7 stage tabs + DSS panel + Results)
ward/
  perception.py         1 Perception        attention.py   2 Attention     memory.py   3 Memory
  reasoning.py          4 Reasoning (rules R1–R12, knowledge graph; knowledge.py = old import name)
  decision.py           5 Decision-making   action.py      6 Action        learning.py 7 Learning
  dss/                  criteria.py (matrix) · mcda.py (WSM, TOPSIS, AHP, sensitivity, Monte Carlo) · explain.py
  pipeline.py           WardSystem.run: one cycle through all seven stages
  evaluation.py         quality evaluation (Results tab)
  data.py, lexicon.py, viz.py, config.py
data/
  cgmacros/             participant 36: CSV, bio data, 59 photos
  demo_inputs/          scenarios E1–E5, voice note + transcript
  dss/                  action catalogue, nutrient table
  templates/            CGM upload template + two-day sample
tests/                  stage, DSS and UI tests (pytest)
docs/                   grading map, method choices, reproducibility log
requirements.txt        runtime · requirements-dev.txt: + pytest · requirements-ml.txt: optional photo/voice models
```

Generated files (memory database, reports, outbox, calendar) go to `outputs/`, which is created automatically.
Set `WARD_OUTPUT_DIR` to put them elsewhere.

## 10. Grading map

Where each criterion of the scoring sheet can be checked; details in [`docs/grading_map.md`](docs/grading_map.md).

| Part A | Where to look |
|---|---|
| T1–T7 seven functions | Tabs 1–7; modules in §3; tests `tests/test_stages.py` |
| D1–D5 DSS | Tab 5: alternatives × 6 criteria (↑/↓), weight sliders, WSM + TOPSIS + AHP + Monte Carlo, recommendation card, contributions and runner-up chart, live what-if and sensitivity |
| E1 single cycle | Stepper; `WardSystem.run`; `test_output_of_each_stage_is_input_of_the_next` |
| E2 reproducibility | §1 and [`docs/reproducibility.md`](docs/reproducibility.md) |
| **Part C** | U1 live with no errors (`tests/test_app.py`) · U2 sidebar input and parameters · U3 stepper + 7 tabs · U4 DSS panel · U5 one-line summary per tab · U6 demo path above |
