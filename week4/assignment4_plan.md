# Assignment 4 plan — Ward routine coaching action ranking

**Status:** specification and implementation handoff, not a completed Assignment 4 application. Prepared after reviewing Lectures 1–6 and Assignments 1–3. All matrix ratings below are **illustrative teaching data**; calculated results are reproducible consequences of those inputs, not measured health outcomes.

## 1. Scope and source inventory

Build a **standalone Streamlit demo** that ranks Ward's eligible routine coaching actions with WSM and TOPSIS. The person using Ward remains the decision maker. Preserve the distinction between routine ranking and upstream safety, confirmation, data-quality, and no-action decisions. Do not add this demo to the existing web application's runtime or connect it to its databases.

The controlling brief is `week4/Assignment 4.docx`: Task 4.1 requires a formal decision problem, at least five alternatives and five criteria, directions, units, constraints, consequences, classifications, matrix and weights; Task 4.2 requires Python inputs, validation, normalization, WSM, TOPSIS, comparison, at least two visualizations and adjustable weights. Streamlit is the selected interface. The brief does not prescribe a particular normalization, report length, or slide count. Implementation, reports and slides are subsequent work.

### Materials reviewed, in week order

| Sources | Scope of review and evidential role |
|---|---|
| `lecture1/theory.md` through `lecture6/theory.md` and their source materials | Cognitive functions; perception/attention/memory; knowledge representation; reasoning/bias; modern architectures; decision problems and DSS. Lecture 6 combines both decks. |
| Root `eng_Syllabus_Cognitive technologies_2026.docx` and `CognitiveTechAndDecisionSupportSys_BiloshchytskaS_FULL_0001.pdf` | Course outcomes and assessment context. The PDF is a 15-page scanned syllabus, **not a textbook**. Full texts of the books in the bibliography were not supplied. Assignment-specific briefs take precedence over the syllabus's generic schedule. |
| `week1/Assignment 1.docx`, `eng_Assignment 1.docx` | Russian and English briefs: ten-function evaluation and nine analysis questions. |
| `week1/Assignment1_Report_Corti.docx`, `Assignment1_Report_Corti_EN.docx` | Entire Russian and English reports, including quantitative claims and limitations. |
| `week1/Assignment1_Presentation_Corti.pptx`, `Assignment1_Presentation_Corti_EN.pptx`, `Assignment1_Presentation_Corti_EN.pdf` | Complete earlier Corti presentations, including slide notes and rendered content. English PDF has 10 slides. |
| `week1/Assignment1_Report_Ward.docx`, `Assignment1_Presentation_Ward.pptx`, `cognitive assignment 1.pdf` | Complete Ward report, 9-slide PowerPoint and 13-page Canva presentation; architecture, ten functions, claims and limitations. |
| `week1/Ward_Speech_Script.md`, `Ward_Speech_Darkhan_Canva.md`, `lecture1_summary.md`, `Лекция_1.pptx` | Full scripts/notes, including bilingual script. Lecture deck is byte-identical to the Lecture 1 source (SHA-256 checked). |
| `week2/Assignment_2_English.docx` | Seven architecture components, component table/diagram, 40 analysis questions and presentation requirements. |
| `week2/Assignment2_Presentation_Ward.pptx`, matching PDF, `Assignment2_Ward_Revised.pdf` | Both 13-page presentation variants and PowerPoint notes. Revised wording narrows the proposed system's scope. |
| `week3/Assignment 3 en.docx` | Four implemented cognitive modules, knowledge entities/rules/queries, at least three six-step scenarios, source/notebook, report and 5–7 slides. |
| `week3/Assignment3_Report_Ward.docx` and PDF | Full report, tables, figures and conclusions; PDF has 7 pages. |
| `week3/Assignment3_Presentation_Ward.pptx` and PDF | Both 7-slide versions and speaker notes. **These are different versions:** the PDF describes the newer web stack. |
| `week3/ward-app/engine/notebooks/Ward_Assignment3_Demo.ipynb` | All 52 cells (zero-based 0–51), code, text, stored tables, model outputs and figures. |
| `week3/ward-app/engine/ward/*.py`, `run_demo.py`, tests, README, dependency/config files | Data loading, perception, attention, memory, lexicon, graph/rules, orchestration and visualization. |
| `week3/ward-app/backend/` | Application source, API routes/schemas, authentication, SQL models/migration, Redis memory, upload processing, Ward integration and tests. |
| `week3/ward-app/frontend/` | App routes/pages, components, four module tabs, role/session logic, API client/types, configuration, unit tests and Playwright scenarios. Generated dependencies/build output are not authored assignment source. |
| `week3/ward-app/README.md`, `docker-compose.yml`, sample configuration | Current deployment architecture and documented operations. Secret environment values were not needed. |
| `engine/data/` and `engine/outputs/` | CSV structure, persona/scenarios, all 59 supplied meal photos visually inspected, voice-file metadata/transcript, stored notebook images, graph image and clinician-summary PDF. |

Presentation text and speaker notes were read alongside rendered slides; PDF figures and notebook outputs were inspected. Saved model outputs are historical evidence, not a claim that pretrained models were rerun in this review. Demos and end-to-end tests that reset existing memory were not run.

## 2. Development across Assignments 1–3

### Week 1: from Corti analysis to Ward's proposed cognitive architecture

Corti is the earlier system-analysis variant, centered on emergency-call recognition and decision support. Its table distinguishes strong perception from partial attention/memory/reasoning/communication, implicit knowledge representation and offline learning; planning and reflection are not demonstrated. Human dispatchers retain decisions. This is useful precedent for marking the strength of evidence rather than equating every useful feature with a complete cognitive function.

The Corti materials report approximately 93–95% detection versus 73% for dispatchers, and a dataset of 108,607 calls, 918 cardiac-arrest cases and 7,211 hours. A cross-region table pairs 95/81/524/7,211 training hours with 3.9/5.5/19.6/42.3% sensitivity. These are **claims reproduced from the submitted analysis**, not independently verified experiments here. The table does not prove that sensitivity is directly proportional to hours or that hours alone caused differences. Absence of public documentation is not proof a capability does not exist.

Ward changes the application to personalized glucose/meal coaching. The Week 1 report marks all ten cognitive functions present, while much of the description is aspirational: continuous learning, learned salience, causal reasoning, weekly planning, voice interaction and autonomous personalized advice. Numbers borrowed from January or other systems are not Ward validation. The later Canva narrative is more careful about likely explanations and the human user's role. The reports supply the requested ten-function table and nine-question discussion, but structural completeness does not validate all functional claims.

**Reusable:** the user/problem definition, cognitive-cycle diagram, human decision role and explicit capability/limitation table. **Do not carry forward as established:** causal effectiveness, continuous neural retraining, or accuracy figures from another product.

### Week 2: explicit components and a narrower prototype boundary

The seven required components are input, perception, attention, memory, learning, decision-making and action. The original and revised decks supply the architecture and component/function/data/technology/output mapping (architecture slide 4; component tables slides 10–11), with decision logic on slide 8 and limitations on slide 12. They address the analysis themes, but do not provide forty separately numbered answers; this review does not certify each question as independently answered.

The revised version specifies CGMacros replay of one persona, no live device, manual/synthetic sleep context, optional images/audio, fixed neural inference and stored preferences rather than online neural training. It proposes PostgreSQL/TimescaleDB/Redis, forecasting models, model registry, FHIR-style integration and future planning. These are architecture options, not evidence of all being implemented.

The action-selection idea already exists:

`Score(action) = Relevance + PreferenceFit − RiskPenalty`

The revised deck places scope/safety checks before ranking permitted actions and a confidence gate before advice. It acknowledges that replay cannot change in response to the recommendation: the observed future glucose is not a counterfactual result of following Ward.

**Reusable:** component boundaries, preference-sensitive ranking, explicit gates, explanations and feedback. Assignment 4 formalizes the numerical ranking rather than expanding the full architecture.

### Week 3: working cognitive pipeline and web application

| Brief requirement | Evidence | Qualification |
|---|---|---|
| Perception | `engine/ward/perception.py`: CGM cleaning/calibration, meal features, rule-based text parsing, optional ViT and Whisper inference | No causal glucose-response forecast; meal response is retrospective. Neural models are pretrained. |
| Attention | `attention.py`: weighted salience, event priorities, confidence gates and IsolationForest | Weights/thresholds are hand-set. IsolationForest is fitted to the available batch, not a clinically validated risk model. |
| Memory | `memory.py`: bounded working memory, SQL long-term tables, feedback/preferences and meal retrieval; backend Redis persistence | Stored feedback changes rules/scores, not neural parameters. Working-memory and deletion behavior differ between standalone engine and web wrapper. |
| Knowledge representation | `knowledge.py`: typed NetworkX graph, relation queries, R1–R11 rules and explanations | Graph paths encode authored associations; they do not establish causal efficacy. |
| ≥3 entities and ≥3 rules | Static graph has 74 concepts, 9 node types, 86 edges, 10 relation types; 11 rules | Adding a person/condition and reported barrier makes the runtime type/relation counts larger. |
| Queries | Contributors, alternatives, actions reducing a state, and symptoms indicating a state | Explicit typed queries are stronger evidence than a generic graph drawing. |
| ≥3 complete scenarios | Five saved E1–E5 notebook demonstrations and six-step traces | Stored results support these examples, not all possible inputs. |
| Source, report, 5–7-slide presentation | Engine notebook/application, 7-page report, 7-slide presentation | Report/PPTX and current PDF/application describe different UI generations. |
| Integration | `pipeline.py` and backend `services/ward_service.py` connect modules; frontend displays four module tabs and feedback | Locally queued clinician review is not proof of external clinical-service integration. |

The brief assigns 15% code, 15% perception, 20% attention, 20% memory, 20% knowledge representation and 10% integration. The evidence above is a coverage assessment, not a predicted grade.

#### Saved scenario evidence

| Scenario | Stored observations | Result and interpretation |
|---|---|---|
| E1, 3 April 2022, analysis 13:45 | Lunch 11:45; 93 g carbohydrate; baseline 111.4, peak 230.2, rise 118.8 mg/dL; quality 0.96; attention 0.91 | Walk score 0.9, swap 0.7, food order 0.6, portion 0.5. User dismisses walking and records a work barrier. |
| E2, 5 April, analysis 13:59 | Lunch 11:59; 40 g carbohydrate; rise −14, peak 188 mg/dL; attention 0.11 | No action; stores meal history. “Stable” here is a rule label for small rise, **not proof all glucose values were in range**. |
| E3, 7 April, analysis 14:36 | Lunch 12:36; 94 g carbohydrate; rise 81.6, peak 189.1 mg/dL; quality 0.97; attention 0.70 | With memory: walk −0.1, swap 0.9. With empty memory: walk 0.9, swap 0.7. This demonstrates persistent preference/history effects. |
| E4, 8 April, 00:25 | Shaky/sweaty input; current 67.8, minimum 60 mg/dL, confirmed-low duration 40 minutes | Safety alert and professional-review summary; saved PDF is evidence of generated output. Not a routine coaching candidate. |
| E5, 9 April, 17:30 | Primary unavailable for 185 minutes; backup raw 59 versus calibrated 92.1 mg/dL; quality 0.38 | Confirmation request rather than routine ranking. |

The notebook ends with 29 stored meal events, 5 recommendations, 2 feedback records, 1 preference and 1 profile. Saved photo results include weak confidences for E1/E2 and high confidence for E3; a bottle can receive an irrelevant food label. These outputs illustrate why photo inference alone is insufficient. The synthetic voice example has a supplied transcript and stored ASR output; the audio file is mono PCM, 16 kHz, 5.0518125 seconds. It was inspected through its metadata and corresponding text/output, not independently re-transcribed.

The supplied `CGMacros-036.csv` has **17,115 rows** from 29 March 2022 09:58 to 10 April 2022 07:12, 30 meal records and 59 image-path records/photos. Columns cover timestamps, Libre/Dexcom glucose, heart rate, activity calories/METs, meal type, calories, carbohydrates, protein, fat, fiber, amount consumed and image path. Dexcom has 14,275 nonempty entries, Libre 17,115, heart rate 14,403 and activity/METs 15,242. The loader removes the exported index column and divides recorded METs by ten. Photos include before/after meals and opaque bottles; they do not provide reliable nutrient ground truth. Some records are implausible, including a 761 g carbohydrate example flagged by the engine.

### Claims reconciled with the current source

| Claim or ambiguity | What the source supports | Consequence for Assignment 4 |
|---|---|---|
| “Streamlit Ward” | Report and original PPTX describe the older UI; current source and updated PDF use Next.js/React, FastAPI, PostgreSQL and Redis-compatible Valkey | New Streamlit demo is a separate project, not a claim about current Week 3 deployment. |
| “Learning from every interaction” | Preference/feedback persistence; pretrained ViT/Whisper inference; IsolationForest fitted to a batch including the current point | Explain preference updates separately from training. No ML dependency is needed for the ranking demo. |
| “Risk-aware action ranking” | Existing score is relevance + preference − penalty, not WSM or TOPSIS | Introduce explicit criteria, units, weights, normalization and two independently computed methods. |
| “Walking barrier excludes walking” | R9 subtracts 0.6; dismissals subtract 0.4 each, bounded; walking can remain in the candidate list | Add an explicit hard eligibility layer in the new demo; distinguish this planned behavior from the old soft penalty. |
| “Clinical escalation covers anomalies” | Low/symptom rules and confirmation/data gates exist; no general high-glucose escalation branch despite a graph association with professional review | Pass only authorized routine states to the demo. Do not claim full safety coverage or invent treatment rules. |
| “Full two-hour response” | `meal_response` completeness tests the fraction of available nonmissing samples, not whether 120 minutes elapsed | Avoid deriving scores from incomplete replay windows; use explicitly synthetic inputs. |
| “Only gaps ≤15 minutes interpolated” | A limit of three interpolated bins can also partly fill a longer gap | Do not treat the prose as an exact data-cleaning specification. |
| “Causal explanation” | Rules link recorded food concepts with possible contributors; one observed meal is not an intervention trial | Label context/evidence scores as illustrative support, not predicted glucose reduction. |
| “High food confidence” | Weak photo evidence agreeing with text may receive a high fused heuristic label | Do not equate heuristic confidence with a calibrated probability. |
| “All text forgotten / only concepts stored” | Web run payloads retain input text/transcripts; memory deletion retains escalated runs and clinical/audit records | Standalone demo uses synthetic data and no patient-memory writes. |
| “Review sent” | Engine generates summary; web application creates a local clinician queue | Do not claim external delivery. |
| Graph totals differ | 74 nodes/9 types/86 edges/10 relations is static; adding Person/condition and a reported barrier yields 75 nodes/10 types/88 edges/12 relations | State whether counts describe static or runtime graph. |

Two additional static findings are relevant to future integration: R10's `(rise or 99)` treats a valid zero rise as missing, and a symptoms-only low-state branch can reach message code requiring low-event fields that may not exist. The engine's meal lookup can select a nearby future meal; the web wrapper adds a future-meal guard. These are source-review findings outside the saved five-case path, not fixes made in this task. Do not import the full pipeline just to rank a matrix.

## 3. Task 4.1 — Formal decision problem

### Decision maker, objective and classification

**Title:** Choose the next feasible routine coaching suggestion in a Ward demonstration.

**Decision maker:** the adult user deciding which suggestion to consider. Ward is an advisory tool. An instructor/evaluator can change preferences to demonstrate the calculation; the application does not execute an intervention.

**Objective:** compare eligible suggestions for a single illustrative routine context, balancing context relevance, preference fit, supporting information, time and practical effort. Return transparent rankings rather than a claim of optimal health outcomes.

**Problem type:** semi-structured. The matrix computations are structured, while defining context, assigning illustrative ratings, choosing weights and judging suitability require human judgment. Computation is deterministic given inputs; real consequences remain uncertain, and no outcome probability distribution is estimated.

**DSS type:** primarily **model-driven**, because WSM and TOPSIS determine rankings; a small knowledge-driven eligibility layer precedes them. It uses a data table, but is not primarily data-driven analytics, document retrieval or group communication.

### Alternatives and possible consequences

These five IDs continue the Week 3 action catalog. All are options to consider in a future routine meal context; they are not simultaneous instructions. A single winner does not represent an optimized sequence or bundle.

| ID | Existing action ID | Alternative | Possible consequence and tradeoff |
|---|---|---|---|
| A1 | `post_meal_walk` | Consider a short post-meal walk | Requires time, space and feasible mobility; may fit the user's routine but can conflict with work. No glucose change is promised. |
| A2 | `swap_alternative` | Choose an available meal alternative | Uses a preferred alternative in the scenario; may require preparation and ingredients. Historical resemblance does not prove benefit. |
| A3 | `food_order` | Consider the meal-order suggestion | Small scheduling/attention burden; only meaningful when the meal's components and timing make it possible. |
| A4 | `reduce_starch_portion` | Consider adjusting the starch portion | Requires an applicable starch component and user acceptance; may reduce meal satisfaction. No portion amount is prescribed here. |
| A5 | `water_instead_of_sugary_drink` | Consider replacing a sugary drink with water | Simple when such a drink is planned and water is available; irrelevant otherwise. |

**Baseline context:** a fictional future lunch includes a starch item, separable protein/vegetable components and a sugary drink; an acceptable alternative meal and water are available; walking is feasible; the user can consider any of the five options. This is a **new synthetic scenario**, not E1 or E3 relabeled: those stored cases do not establish that all five actions are eligible.

### Gates and hard constraints before scoring

1. Require an explicit upstream status from the scenario: `routine_eligible`, `safety_alert`, `confirmation_required`, `insufficient_data`, or `no_action`. Only `routine_eligible` permits ranking. Missing/unknown status fails closed with an explanation. Do not reinterpret a clinical measurement or create new medical thresholds.
2. Safety and confirmation states remain outside the alternatives table. “Seek review” is not an action that competes with convenience in a weighted sum. Display the upstream status; the standalone demo does not implement treatment or clinical triage.
3. Check action-specific availability/applicability. A1 requires walking feasible; A2 requires an available, user-approved alternative; A3 requires applicable meal components/timing; A4 requires an applicable starch component; A5 requires a sugary drink and available water. Any known disallowed ingredient/explicit user prohibition excludes the relevant option before ranking.
4. Treat **cannot perform** as exclusion; treat **would prefer another option** as a lower preference rating. This strengthens the old walking-barrier behavior intentionally. Every excluded row remains visible in an audit table with its reason, but does not enter normalization or ideal points.
5. Recompute on the feasible set after exclusions. Zero eligible actions produces no ranking; one eligible action is labeled “only eligible option,” with neutral method scores 0.5 and rank 1, not evidence of superiority. The baseline still supplies the brief's five alternatives.
6. Time/effort are tradeoffs, unless the scenario explicitly declares a hard maximum time; then exclude actions exceeding it before scoring. No amount of benefit can compensate for a hard constraint.

These checks are a transparent **demonstration contract**, not a validated healthcare policy. Reuse the ordering of Ward's existing gates, while documenting that the original code has incomplete safety coverage.

### Criteria, units, directions and weights

| Key | Criterion and operational interpretation | Unit/range | Direction | Weight | Rationale |
|---|---|---|---|---:|---|
| `relevance` | Fit to the fictional meal/context | 0–10 points | Benefit | 0.30 | Most weight to addressing the stated situation. |
| `preference` | User's stated willingness/fit | 0–10 points | Benefit | 0.25 | Preserve Ward's personalization concept. |
| `support` | Strength of available scenario information supporting consideration of this option | 0–10 points | Benefit | 0.20 | Favor options whose applicability is better supported. **Not clinical efficacy or probability.** |
| `time_min` | Estimated additional time for the fictional option | Minutes, 0–120 | Cost | 0.15 | Recognize scheduling burden. |
| `effort` | Practical complexity/coordination, excluding elapsed time | 0–10 points | Cost | 0.10 | Account for friction beyond minutes. |

Weights sum to **1.00**. They are preliminary analyst preferences for teaching, not learned or clinically established weights. Avoid double-counting time and effort: a wait can be long but easy; arranging ingredients can be quick but complex. Relevance concerns the present task, preference concerns willingness, support concerns available information; they must not all restate the same judgment.

For benefit ratings, 0 means no support/fit, 5 moderate, 10 strongest within the declared rubric. Effort 0 means negligible complexity, 5 moderate and 10 very difficult. We assume these ratings can be treated as interval-like values for the demonstration; WSM/TOPSIS would be questionable if they were only ordinal labels. Use synthetic values rather than inventing calibrated estimates from the small replay dataset.

### Initial 5 × 5 decision matrix

| Alternative | Relevance ↑ | Preference ↑ | Support ↑ | Time (min) ↓ | Effort ↓ |
|---|---:|---:|---:|---:|---:|
| A1 Walk | 9 | 6 | 7 | 15 | 6 |
| A2 Meal alternative | 8 | 9 | 8 | 10 | 5 |
| A3 Meal order | 7 | 7 | 5 | 2 | 2 |
| A4 Starch portion | 8 | 5 | 6 | 1 | 4 |
| A5 Water alternative | 6 | 8 | 6 | 1 | 1 |

**Every value is illustrative**, including time. For example, A2 intentionally combines high preference/support with greater burden; A5 combines low burden with lower relevance. The numbers are not outputs of Ward's existing neural models, physiological predictions, or estimates of avoided glucose excursions.

## 4. Task 4.2 — Input and validation contract

Use a `pandas.DataFrame` indexed by unique `alternative_id`; criterion columns are ordered by an explicit metadata list. Store labels/action IDs separately so text cannot enter arithmetic. Each criterion defines key, label, unit, direction, lower/upper bounds and weight. The baseline files will contain the matrix above, these five metadata records and a scenario with explicit gate/eligibility fields.

Validate before calculating:

- At least one row for a general run; baseline fixture exactly five rows and five criteria. Nonempty unique alternative/criterion IDs; all declared criteria present exactly once; no unknown criterion columns or missing/extra weight keys. Align by keys, never accidental dictionary position.
- Numeric inputs only: allow numeric CSV strings to be explicitly converted once; reject blanks, missing cells, booleans, malformed strings, NaN and positive/negative infinity. Report row and criterion. Do not impute or silently drop rows/columns.
- Values must satisfy declared bounds. Minutes cannot be negative. Rating bounds are inclusive 0–10. Check excluded rows too, so an exclusion cannot hide malformed source data.
- Directions must be exactly `benefit` or `cost`. This version accepts nonnegative criterion values; a future criterion requiring negatives needs an explicit model revision.
- Weights must be finite, nonnegative, complete and have positive total. Accept a sum within absolute tolerance `1e-9` of 1; divide by that near-one sum to remove floating-point residue and display the effective weights. Otherwise reject and disable recalculation. Zero weights are allowed.
- UI may offer an **explicit** “Normalize entered weights” button, dividing nonnegative finite entries by their positive total. Show the revised vector before calculation. Never silently repair negative/all-zero/missing weights or a materially wrong sum. Never keep presenting a stale winner as the result of invalid edits.
- Validate the scenario status and action eligibility fields; missing fields do not default to eligible. No score or weight can override a failed gate.

Maintain full double precision internally; display six decimal places and export unrounded values. Validation errors are actionable messages, not stack traces.

## 5. Exact numerical specification

Let the eligible matrix be \(X=(x_{ij})\), with \(m\) alternatives, \(n\) criteria and weights \(w_j\ge0\), \(\sum_jw_j=1\). All minima, maxima, norms and ideals below use **only eligible alternatives**.

### WSM: direction-aware min–max normalization

Let \(a_j=\min_i x_{ij}\), \(b_j=\max_i x_{ij}\). For a nonconstant column:

\[
u_{ij}=\begin{cases}
(x_{ij}-a_j)/(b_j-a_j),&\text{benefit},\\
(b_j-x_{ij})/(b_j-a_j),&\text{cost}.
\end{cases}
\]

A column is constant when `b_j == a_j` after validated numeric parsing. Set all its utilities to **0.5**, display a constant-column notice and keep its weight unchanged. This adds the same contribution to every option and cannot distinguish them. Do not independently renormalize the remaining weights. Near-constant but unequal columns use the formula and should be flagged for user inspection if their range is below `1e-9 × max(1, |a_j|, |b_j|)`; they are not silently collapsed.

Weighted contributions are \(q_{ij}=w_ju_{ij}\); the WSM score is \(S_i=\sum_jq_{ij}\). Larger is better. If every positive-weight criterion is constant, all alternatives tie at 0.5. Values are relative to this feasible set, not absolute quality measures.

### TOPSIS: vector normalization and direction-aware ideals

Use the **raw validated eligible matrix**, not the WSM utility matrix:

\[
n_j=\sqrt{\sum_i x_{ij}^2},\quad r_{ij}=x_{ij}/n_j,\quad v_{ij}=w_jr_{ij}.
\]

For a zero-norm column (all zero under the nonnegative contract), set every \(r_{ij}=0\). A nonzero constant column has identical normalized values for all rows. In both cases it contributes zero distance; retain its weight and display the condition.

\[
v_j^+=\begin{cases}\max_i v_{ij}&\text{benefit}\\\min_i v_{ij}&\text{cost}\end{cases},\qquad
v_j^-=\begin{cases}\min_i v_{ij}&\text{benefit}\\\max_i v_{ij}&\text{cost}\end{cases}.
\]

\[
D_i^+=\sqrt{\sum_j(v_{ij}-v_j^+)^2},\quad
D_i^-=\sqrt{\sum_j(v_{ij}-v_j^-)^2},\quad
C_i=\frac{D_i^-}{D_i^++D_i^-}.
\]

Larger \(C_i\) is preferred. If `Dplus + Dminus <= 1e-15`, assign **0.5** and flag “no numerical separation from the ideals.” If only \(D_i^+=0\) and the denominator is positive, closeness is 1; if only \(D_i^-=0\), it is 0. All-zero-weight vectors were already rejected. No division by zero should reach the interface.

### Ranking and ties

Rank each method independently, descending by unrounded score. A tie group includes scores within absolute `1e-9` of that group's maximum score; compare with the group anchor, not successively with the preceding row (avoids chaining). Use **competition ranks**, e.g. 1, 1, 3. Within a tied group, sort by stable alternative ID solely for display. Report all first-place alternatives; never imply the first displayed ID is a unique winner. Rounding to six decimals must not create or break a computational tie.

## 6. Calculated baseline results

The tables below were calculated with Python standard-library arithmetic and independently checked using NumPy. All intermediate matrices and scores agree within absolute `1e-12`. Printed values are rounded, so recomputing from the printed tables can introduce small differences.

### WSM utility matrix U

| ID | Relevance | Preference | Support | Time utility | Effort utility |
| --- | --- | --- | --- | --- | --- |
| A1 | 1.000000 | 0.250000 | 0.666667 | 0.000000 | 0.000000 |
| A2 | 0.666667 | 1.000000 | 1.000000 | 0.357143 | 0.200000 |
| A3 | 0.333333 | 0.500000 | 0.000000 | 0.928571 | 0.800000 |
| A4 | 0.666667 | 0.000000 | 0.333333 | 1.000000 | 0.400000 |
| A5 | 0.000000 | 0.750000 | 0.333333 | 1.000000 | 1.000000 |

### WSM weighted contributions Q

| ID | 0.30 × relevance | 0.25 × preference | 0.20 × support | 0.15 × time utility | 0.10 × effort utility | Sum |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | 0.300000 | 0.062500 | 0.133333 | 0.000000 | 0.000000 | 0.495833 |
| A2 | 0.200000 | 0.250000 | 0.200000 | 0.053571 | 0.020000 | 0.723571 |
| A3 | 0.100000 | 0.125000 | 0.000000 | 0.139286 | 0.080000 | 0.444286 |
| A4 | 0.200000 | 0.000000 | 0.066667 | 0.150000 | 0.040000 | 0.456667 |
| A5 | 0.000000 | 0.187500 | 0.066667 | 0.150000 | 0.100000 | 0.504167 |

For A2: relevance utility `(8−6)/(9−6)=2/3`; time utility `(15−10)/(15−1)=5/14`. Its score is `0.30×2/3 + 0.25×1 + 0.20×1 + 0.15×5/14 + 0.10×1/5 = 0.7235714285714285`.

### TOPSIS column norms and normalized matrix R

Column sums of squares are **294, 255, 210, 331, 82**; norms are their square roots.

| Relevance | Preference | Support | Time | Effort |
| --- | --- | --- | --- | --- |
| 17.146428 | 15.968719 | 14.491377 | 18.193405 | 9.055385 |


| ID | Relevance | Preference | Support | Time | Effort |
| --- | --- | --- | --- | --- | --- |
| A1 | 0.524891 | 0.375735 | 0.483046 | 0.824475 | 0.662589 |
| A2 | 0.466569 | 0.563602 | 0.552052 | 0.549650 | 0.552158 |
| A3 | 0.408248 | 0.438357 | 0.345033 | 0.109930 | 0.220863 |
| A4 | 0.466569 | 0.313112 | 0.414039 | 0.054965 | 0.441726 |
| A5 | 0.349927 | 0.500979 | 0.414039 | 0.054965 | 0.110432 |

### TOPSIS weighted matrix V and ideals

| ID | Relevance | Preference | Support | Time | Effort |
| --- | --- | --- | --- | --- | --- |
| A1 | 0.157467 | 0.093934 | 0.096609 | 0.123671 | 0.066259 |
| A2 | 0.139971 | 0.140900 | 0.110410 | 0.082447 | 0.055216 |
| A3 | 0.122474 | 0.109589 | 0.069007 | 0.016489 | 0.022086 |
| A4 | 0.139971 | 0.078278 | 0.082808 | 0.008245 | 0.044173 |
| A5 | 0.104978 | 0.125245 | 0.082808 | 0.008245 | 0.011043 |
| Ideal best | 0.157467 | 0.140900 | 0.110410 | 0.008245 | 0.011043 |
| Ideal worst | 0.104978 | 0.078278 | 0.069007 | 0.123671 | 0.066259 |

For A2, `v(time)=0.15×10/√331=0.0824474564893969`. The best time coordinate is the **minimum**, `0.15×1/√331=0.00824474564893969`. Use all five coordinate differences in the Euclidean distance; do not minimize benefit columns or maximize cost columns by mistake.

### Distances, scores and rank comparison

| ID | WSM score | WSM rank | D+ | D− | TOPSIS C | TOPSIS rank |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | 0.495833 | 3 | 0.136998 | 0.061336 | 0.309256 | 5 |
| A2 | 0.723571 | 1 | 0.088110 | 0.093176 | 0.513971 | 4 |
| A3 | 0.444286 | 5 | 0.064102 | 0.121349 | 0.654345 | 2 |
| A4 | 0.456667 | 4 | 0.078020 | 0.123394 | 0.612638 | 3 |
| A5 | 0.504167 | 2 | 0.061336 | 0.136998 | 0.690744 | 1 |

For A2, `C = 0.09317559298206804 / (0.08811006898900499 + 0.09317559298206804) = 0.5139711103955682`.

### Unrounded score fixtures for future tests

In A1–A5 order, use these independently checked reference values rather than testing against six-decimal display text:

```json
{
  "wsm": [0.49583333333333335, 0.7235714285714285, 0.4442857142857143, 0.45666666666666667, 0.5041666666666667],
  "topsis": [0.30925638710503506, 0.5139711103955682, 0.6543451089172387, 0.6126375801385743, 0.6907436128949649],
  "wsm_ranks": [3, 1, 5, 4, 2],
  "topsis_ranks": [5, 4, 2, 3, 1]
}
```

For intermediate matrices, derive independent exact/reference expressions from the integer input matrix and formulas, rather than using the production functions as their own test oracle. Compare displayed rounded tables at display precision; compare full-precision fixtures at the stated numerical tolerance.

### Why the methods disagree

- **WSM winner:** A2. Full order: **A2 → A5 → A1 → A4 → A3**.
- **TOPSIS winner:** A5. Full order: **A5 → A3 → A4 → A2 → A1**.
- WSM maps each observed criterion range onto 0–1. A2's strong preference/support receives large contributions; its time and effort penalties do not cancel them.
- Vector normalization preserves differences relative to each column's length. The weighted time-coordinate range is about 0.115426, whereas the weighted relevance range is about 0.052489 and support range about 0.041404. Thus time still separates alternatives strongly even with a 0.15 weight. A5 is close to the ideal on both costs and reasonably good on preference.
- TOPSIS uses Euclidean geometry around a hypothetical ideal that need not be an actual option. Squaring coordinate differences also means weighting affects distances differently from linear WSM summation. A2's distance from the ideal time/effort values matters substantially.

The same nominal weight vector does not imply identical tradeoffs across differently normalized methods. Do not average their scores or announce one as objectively correct. Show both, explain the assumptions, and let the decision maker examine sensitivity. Both methods can exhibit changed rankings when alternatives are added/removed because normalization references change. WSM min–max is invariant to positive affine changes within a column; vector TOPSIS is invariant to positive multiplicative unit scaling, but generally not translation. Preserve units and rating origins.

## 7. Streamlit interface specification

Use a single Streamlit application with a clear reading order:

1. **Context and scope:** title, synthetic-data label, selected scenario and upstream status. If blocked, show why routine ranking is unavailable. Display the decision maker and objective.
2. **Inputs:** raw matrix with units/directions and action labels; metadata table; eligibility controls with visible reasons; five editable weights and their current total. Optional matrix editing uses the same validator. A reset button restores only the demo's in-memory baseline.
3. **Apply changes:** a form validates the whole input atomically and recalculates. “Normalize entered weights” is separate and explicit. On invalid edits, show field-specific errors and no current result; optionally keep the previous result collapsed and labeled with its old inputs, never as the new answer.
4. **Feasible set:** show eligible count and a separate excluded-actions table. Hard gates cannot be bypassed by weight editing. Zero/one eligible option receives the specified special behavior.
5. **Results:** method-specific winner(s), scores and competition ranks; side-by-side ranking table with rank differences. State whether the winner sets and full rankings agree.
6. **Calculation tabs:** raw eligible X, WSM U, WSM contributions Q, TOPSIS norms/R/V, ideal best/worst, D+/D−/C. Each view includes its formula and direction labels. Explain constants/zero norms/ties in notices.
7. **Visualizations:** two score-bar panels (one per method; scores are not interchangeable) and a heatmap of the WSM benefit-oriented utility matrix with a fixed 0–1 color range. Provide numeric values and accessible labels. An optional ranking comparison chart can connect each action's two ranks, with rank 1 at the top. Tables remain available without color.
8. **Sensitivity and export:** baseline, time-focused and relevance-focused presets; show the selected effective weights and recompute both methods. Download a CSV of inputs/results and JSON of metadata, eligibility reasons, weights, normalization policy/version and unrounded intermediates. Exports are demo artifacts, not patient records.

Use Streamlit's standard table/chart capabilities plus pandas/NumPy; Altair can provide labeled bars and the heatmap. No hosted model, API key, login, live CGM, PostgreSQL, Redis, photo/voice model or external messaging is needed. Do not reuse the Week 3 deployment ports, credentials or memory database.

## 8. Implementation handoff

### Proposed project layout (not yet created)

```text
week4/
  assignment4_plan.md
  ward_mcdm_demo/
    app.py                    # Streamlit forms, tables, charts, downloads
    model.py                  # pure WSM/TOPSIS calculations and tie ranking
    validation.py             # schema, types, ranges, directions, weights
    eligibility.py            # scenario gate and action constraints
    data/
      alternatives.csv        # five-row baseline matrix and identifiers
      criteria.json           # ordered units, directions, bounds, weights
      scenarios.json          # synthetic baseline and gate/exclusion cases
    tests/
      test_validation.py
      test_model.py
      test_eligibility.py
      test_scenarios.py
    requirements.txt
    requirements-dev.txt
    README.md
```

Use Python 3.12 in a separate virtual environment. Runtime dependencies: `streamlit`, `pandas`, `numpy`, `altair`; development dependency: `pytest`. During implementation, record and pin the versions actually tested; do not copy unverified version comments from Week 3. No ML training/downloads are required. `model.py` and `validation.py` must not import Streamlit or the Ward pipeline; calculations remain usable from tests or a future notebook.

### Data contracts

`alternatives.csv` has `alternative_id, action_id, label, relevance, preference, support, time_min, effort`, using the five rows in Section 3. `criteria.json` contains the five ordered criterion definitions and baseline weights. `scenarios.json` contains an ID/title, upstream status, action-applicability booleans, explicit prohibitions, optional hard time limit and a plain-language rationale. Scenario files must not contain a fabricated patient's real identity or clinical measurements.

Keep descriptive metadata separate from the numeric DataFrame. All result tables use alternative IDs as keys. `ResultBundle` contains the validated raw/eligible matrices, exclusion log, effective weights, criterion metadata, WSM U/Q/scores/ranks, TOPSIS norms/R/V/ideals/distances/closeness/ranks, tie groups and notices. Include a policy version such as `ward-mcdm-v1`; changing normalization rules requires a version change.

### Function interfaces

| Function | Inputs | Outputs / behavior |
|---|---|---|
| `load_demo_data(data_dir)` | Local sample-data directory | Raw alternatives DataFrame, ordered criterion records, scenario records; no database access. |
| `validate_inputs(frame, criteria, weights)` | Full matrix including excluded candidates, metadata and weight mapping | Validated numeric frame, canonical aligned weight Series, notices; or structured validation errors. No silent correction beyond near-one weight residue. |
| `evaluate_eligibility(actions, scenario)` | Validated action catalog and explicit scenario fields | Global status, eligible IDs and excluded-ID/reason table; no numerical scoring. |
| `normalize_wsm(X, criteria)` | Eligible numeric matrix and directions | Utility DataFrame, column min/max and constant/near-constant notices. |
| `calculate_wsm(U, weights)` | Utility matrix and aligned weights | Contribution DataFrame and score Series. |
| `calculate_topsis(X, criteria, weights)` | Raw eligible matrix, directions, weights | Norm Series, R/V DataFrames, ideal vectors, distance and closeness Series, notices. |
| `rank_scores(scores, tolerance=1e-9)` | Finite score Series keyed by ID | Competition rank Series, deterministic display order, tie groups/winner set. |
| `compare_methods(wsm_ranks, topsis_ranks)` | Two ID-aligned rank Series | Rank table, winner agreement and differences. Never merge by row position. |
| `run_analysis(validated_inputs, scenario)` | Validated objects | ResultBundle or blocked/empty/one-option outcome; orchestrates gates before numerical ranking. |
| `render_results(bundle)` | ResultBundle only | Streamlit output, including all calculation steps and notices. No recomputation with different hidden inputs. |

All mathematical functions are pure: no mutations of input frames, filesystem writes, memory resets, network calls or patient feedback writes. Store only UI state in `st.session_state`. Cache static sample loading if useful, but do not cache a ranking without all matrix, direction, weight and eligibility inputs in its cache key.

### Implementation sequence

1. Create the new folder and synthetic fixtures exactly matching this plan; retain previous submissions unchanged.
2. Implement schema validation and eligibility first. Verify blocked/excluded cases before any ranking function is callable.
3. Implement WSM and TOPSIS separately from these formulas. Add independent golden numerical tests from Section 6 and key-based alignment checks.
4. Implement stable tie handling and zero/one-option outcomes. Add constant/zero-column and invalid-data tests.
5. Add the Streamlit form, validation feedback, calculation tabs, score charts, heatmap and exports.
6. Add presets and demonstration scenarios; verify shown weights, tables, charts and downloaded values all derive from the same ResultBundle.
7. Run tests in the new demo environment, launch `streamlit run app.py` from `ward_mcdm_demo/`, and manually verify the scenarios below. Record tested dependency versions and exact launch instructions in README.
8. Only in subsequent work, prepare any requested report/slides from verified outputs. Keep their UI description, formulas and screenshots synchronized with the actual demo.

### Demonstration scenarios and expected observations

| Scenario | Inputs/change | Expected observation |
|---|---|---|
| Baseline | All five eligible; weights 0.30/0.25/0.20/0.15/0.10 | WSM A2 first; TOPSIS A5 first; full results match Section 6. |
| Time-focused | Weights 0.10/0.10/0.10/0.50/0.20 | Both methods select A5. WSM order A5/A3/A4/A2/A1, scores 0.808333/0.707619/0.680000/0.485238/0.191667. TOPSIS order A5/A3/A4/A2/A1, scores 0.945398/0.892579/0.842576/0.353097/0.054602. |
| Relevance-focused | Weights 0.70/0.10/0.10/0.05/0.05 | Both select A1; WSM score 0.791667, TOPSIS 0.705919. Lower ranks still differ: WSM A1/A2/A4/A3/A5; TOPSIS A1/A4/A2/A3/A5. |
| Walking impossible | Baseline weights; walking-feasible=false | A1 excluded before extrema/norms; four-row calculations shown. Changing A1's scores or weight preferences cannot reintroduce it. |
| No sugary drink | Baseline; sugary-drink-present=false | A5 excluded with an applicability reason; recompute on four options rather than merely hiding it from the final chart. |
| Upstream safety/confirmation/data/no-action | Each blocking status in turn | No routine ranking, no winner; display status and reason. |
| One/zero eligible | Explicit prohibitions remove four/all five | One option: neutral 0.5/rank 1 and “only eligible option”; zero: no scores/ranks. |
| Invalid edit | Delete a cell, enter nonnumeric text, set negative or all-zero weights, or set total 0.9 | Precise validation feedback; no stale current ranking. |
| Tie/constant | Duplicate identical rows; then make every column constant | Duplicate rows share ranks; all-constant case gives both scores 0.5 and all rank 1. |

The changed-weight numerical results above were also calculated during planning; they are not guesses about how the future UI will behave.

## 9. Verification and acceptance checklist

### Completed during this planning task

- Lecture sources were processed in order, including slide notes, rendered image-only material, all supplied notebooks and saved outputs, images, glossary and self-check documents. Each `theory.md` has a source/coverage map, explanations, examples, limitations and revision connections.
- Corrected the Lecture 2 embedding-comparison arithmetic rather than repeating the slide's conclusion. Distinguished the random CNN demonstration from pretrained-model inference. Preserved notebook code and stated execution limitations.
- Ran the supplementary standard-library examples in Lectures 1, 4 and 6; outputs matched the notes. Lecture 5 has no executable source example. Specialized neural/ontology examples were reviewed from source and saved outputs, not represented as newly executed experiments.
- Read all assignment versions and authored application source/tests. Inspected stored figures, photos and clinician output. The voice file's content was assessed through the supplied transcript/stored ASR output, with audio metadata verified; no independent audio transcription was performed.
- Ran the **seven existing engine tests: 7 passed**, using a temporary Python environment and pytest temporary database, optional photo/voice models disabled. This verifies those tests and five deterministic scenarios, not clinical validity or every static edge case. The real demo memory was not reset. Backend/frontend/end-to-end suites were read but not rerun; no full-stack launch was needed for this plan.
- Checked the 5 × 5 baseline, three benefit/two cost directions, weight sum 1, range bounds, and all WSM/TOPSIS intermediate values using two independent implementations (standard-library scalar arithmetic and NumPy arrays), matching to `1e-12`.
- Kept existing lecture files/submissions/application source intact. Only six lecture notes and this plan are deliverables from this task. Temporary extraction/rendering/calculation files are outside the course folders.

### Future tests required for implementation

| Area | Test and required outcome |
|---|---|
| Baseline arithmetic | Golden U, Q, norms, R, V, ideals, distances, scores and ranks match Section 6 at `1e-10` against unrounded fixtures. |
| Missing/non-numeric values | Blank/NaN/text/infinite/bool values identify row and criterion; no output ranking. Numeric CSV strings convert explicitly. |
| Matrix/schema | Duplicate IDs/criteria, incomplete rows, unknown columns/weight keys, missing keys and invalid directions fail. Permuting rows/columns does not change ID-aligned results. |
| Weight validation | Negative, missing, NaN/infinite and all-zero weights fail; sum 0.9 fails; near-one sum within tolerance is canonicalized and reported; explicit normalization button is tested. |
| Criterion directions | A better benefit or lower cost cannot make an option worse relative to a fixed identical comparison under a one-criterion test. Cost ideal must be minimum. |
| Ties | Exact and within-tolerance ties use 1,1,3; scores outside tolerance differ; anchor-based grouping prevents chaining; ID order is deterministic; display rounding does not control ranks. |
| Constant criteria | Nonzero constant and all-zero columns produce finite outputs; WSM utilities 0.5; TOPSIS distance contribution 0; weights unchanged. All informative weights zero gives a complete tie. |
| Zero distances | All identical rows give C=0.5; an exact positive ideal with nonzero denominator gives C=1; exact negative ideal gives C=0. |
| Preference changes | Baseline/time/relevance preset winners and scores match documented calculations; no cache leakage. |
| Excluded actions | Excluded row cannot win, affect normalization or ideal points, or appear as ranked; exclusion reasons are preserved. Gates block all ranking. |
| Zero/one alternatives | Correct explicit outcomes without empty-array exceptions or misleading superiority claims. |
| Scaling and numerical behavior | Positive unit scaling gives same scores for these formulas; TOPSIS translation need not. Near-constant warnings and full-precision exports work. |
| Integration/UI | Invalid edits clear current results; all tabs/charts/downloads use one input snapshot; reset restores only this demo's session state. |
| Preservation | Demo does not read/write Week 3 memory databases or invoke reset functions, and works without model downloads or web-stack services. |

### Requirement-to-deliverable mapping

| Brief requirement | Planned deliverable / acceptance evidence |
|---|---|
| Task name, DM, objective, consequences | README/report section derived from Section 3; corresponding interface explanation. |
| ≥5 alternatives, ≥5 criteria, units/directions | Five-row/five-criterion fixtures; raw matrix and metadata table visible. |
| Constraints and classifications | Eligibility module/audit table; semi-structured, model-driven explanation. |
| Initial weights sum 1 | Criterion metadata, UI total, validator and baseline tests. |
| Python/pandas inputs | DataFrame loader with explicit key alignment and sample CSV/JSON. |
| Validation | `validation.py`, structured UI errors and negative tests. |
| Separate normalized matrix | WSM U and TOPSIS R displayed independently with their distinct formulas. |
| WSM scores and ranking | Contribution table, total scores and competition ranks. |
| TOPSIS full calculation | Norms, R/V, ideals, D+/D−/C and ranking tabs. |
| Compare methods and explain differences | Joined rank table, winner agreement, baseline explanation and presets. |
| ≥2 visualizations | Score-bar panels and utility heatmap; optional rank comparison. |
| Editable weights/recalculation | Streamlit form, explicit normalization option and reset/presets. |
| Reproducible execution | README commands, tested dependency pins, fixed fixtures and passing test record. |

## 10. Lecture concepts reused

Lecture 1 provides the cognitive-system framing and separates functions from implementation claims. Lecture 2 explains how perception, attention and memory prepare evidence but do not themselves prove an action's utility. Lecture 3 supplies explicit action concepts, relations and eligibility rules. Lecture 4 motivates transparent assumptions, alternative explanations and resistance to automation/anchoring bias. Lecture 5 separates a model's capabilities from the surrounding architecture and distinguishes stored preferences from training. Lecture 6 supplies objectives, decision makers, alternatives, criteria, constraints, consequences, structuredness and DSS categories.

The Assignment 4 contribution is a small, inspectable multicriteria decision model built on Ward's established action-selection concept. Its success criterion is **correct, reproducible and understandable ranking under stated synthetic assumptions**, with hard constraints enforced first and the human retaining the final choice.
