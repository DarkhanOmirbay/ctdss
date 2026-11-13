# Method choices and limitations

For each module: what it does, the method, why we chose it, the alternative we considered, and its limits.
File and function names are given so the code can be opened during the defense.

## 1. Perception — `ward/perception.py` · `perceive(raw, replay)`

- **Input → output:** `RawInput` → `PerceptionResult`. The input is the CGM and activity replayed up to the
  analysis time, plus the meal log, text, photo and voice. The output is:
  - the clean signal and a quality score with flags;
  - glucose features;
  - the meal response;
  - foods and symptoms;
  - events.
- **Method:**
  - **Cleaning:** both sensors (Dexcom, Libre) are resampled to 5 min. Implausible values are removed, and gaps
    of 15 min or less are interpolated. The backup sensor is calibrated to the primary with a rolling 24-hour
    median offset, and agreement is checked.
  - **Meal-response features:** pre-meal baseline (30 min), peak, rise, minutes above 180, time to peak, iAUC,
    fastest rate of rise, mean METs in the 2 h after the meal.
  - **Text:** rule-based NLP with tokens, plurals, a multi-word food lexicon and negation ("no rice").
  - **Optional models:** a ViT fine-tuned on Food-101 for photos and Whisper tiny for voice.
- **Why:** sensor data is noisy and has gaps. Every step keeps a quality flag instead of fixing data silently, and
  low quality later blocks autonomous coaching. Rules for text are transparent and run offline.
- **Alternative considered:** an LLM to read the meal note. Rejected: the assignment does not accept one prompt
  imitating functions, it would not run offline, and its output cannot be traced.
- **Limits:** the food lexicon is English and fixed. The photo model was trained on restaurant dishes and is
  confident only on some meals, so the user's text wins when they disagree.

## 2. Attention — `ward/attention.py` · `attend(perception, select_threshold)`

- **Input → output:** `PerceptionResult` → `AttentionResult`: a ranked list, the focus item, selected and ignored
  items with reasons.
- **Method:**
  - **Meal importance** = 0.30·rise + 0.20·peak + 0.15·time > 180 + 0.10·speed + 0.15·deviation from the
    person's usual rise + 0.10·no activity afterwards. Each part is scaled to 0–1.
  - **Deviation:** a robust z-score, (rise − median) / (1.4826 · MAD), over earlier meals of the same type.
  - **Novelty:** an IsolationForest (200 trees) over the person's meal responses marks unusual ones.
  - **Fixed priorities** for non-meal items: confirmed low 1.00, symptoms 0.90, … a sensor-offset false low 0.10.
  - **Threshold:** items at or above it (0.40, a UI slider) are selected.
  - **Confidence gate:** selected items with low confidence go to "needs confirmation".
- **Why:** safety items must win regardless of anything else. The meal score uses named weights that a clinician
  can read and change. IsolationForest adds a data-driven "this is unusual for you" signal.
- **Downstream:** Reasoning builds facts only from selected items. A test shows that raising the threshold
  changes the conclusion.
- **Limits:** the weights are a design choice, not learned. Novelty needs at least 8 earlier meals.

## 3. Memory — `ward/memory.py` · `remember(attention, store)`

- **Input → output:** `AttentionResult` → `MemoryResult`: what was retrieved, what was written, the record counts
  and a snapshot of working memory.
- **Working memory:** the last 3 h of readings, the selected items and the session log. It is cleared on restart.
- **Long-term memory:** SQLite through SQLAlchemy. Tables: meals, recommendations, decisions, feedback,
  preferences/barriers, learned parameters and the learning log.
- **Retrieval for this cycle:**
  - barriers (e.g. "walking: after lunch at work");
  - the feedback history per action;
  - the meal log (the training data for Learning);
  - stable meals of the same type (the evidence for R10);
  - similar meals (±25 g carbohydrate).
- **Why:** a coach must remember what worked and what the person cannot do. SQLite is persistent and
  inspectable, and the person can delete it with **Forget memory**.
- **Proof that it influences results:** the same E3 input without long-term memory gives:
  - walk allowed (the barrier is gone);
  - personal evidence 0 instead of 3.25;
  - a different swap plan;
  - no personal model.
- **Privacy:** e-mail addresses and phone numbers are removed from notes before storage. Photo paths are stored
  only with consent.

## 4. Reasoning — `ward/reasoning.py` · `reason(memory, kb)`

- **Input → output:** `MemoryResult` → `ReasoningResult`: the state, the fired rules in order with "because",
  the candidate alternatives, constraints, evidence and risk.
- **Method:** forward chaining over 12 IF–THEN rules until nothing new follows. The knowledge graph (networkx,
  74 nodes, 86 edges) links:
  - dish → component → food group → nutrient → glucose state → action;
  - barriers that block actions;
  - healthier alternatives.

  | Rules | What they do |
  |---|---|
  | R1–R4 | Safety and data quality: symptoms, hypoglycaemia, unverified low, confidence gate |
  | R5–R6 | Spike or stable response |
  | R7 | Carbohydrate attribution through graph paths |
  | R8 | Candidate actions |
  | R9 | Stored barriers → constraints |
  | R10 | Personal evidence from memory |
  | R11 | Walking risk |
  | R12 | No change needed |

- **Why:** every conclusion has a visible reason and safety rules come first. Rules and graph paths can be tested
  one by one.
- **Alternative considered:** a Bayesian network. Rejected: there is too little data to estimate its tables, and
  the explanations would be harder to read.
- **Limits:** the rules and the graph are hand-built from guidelines and our judgement, not learned.

## 5. Decision-making — `ward/decision.py` · `decide(reasoning, state)`

- **Input → output:** `ReasoningResult` and the learned state → `DecisionResult`: the status, Ward's proposal,
  the DSS problem and ranking, and the state that was used.
- **Method:**
  - **Safety gate first:** hypoglycaemia → safety alert and professional review; unverified low → fingerstick
    check; low confidence → ask first.
  - **Otherwise:** the DSS matrix is ranked by WSM with Ward's **policy weights**. The top alternative is the
    system's own choice; "keep routine" means no action.
- **Why:** Ward has its own decision by criteria and utility, not just a prediction. The human then sees the same
  matrix in the DSS panel and makes the final decision.

## 6. Action — `ward/action.py` · `act(decision, ctx, choice=None)`

- **Input → output:** `DecisionResult` (and the human's choice) → `ActionResult`: the message, files and record
  ids.
- **Outputs:**
  - a coaching message;
  - a PDF report;
  - recommendation and decision records in the database;
  - a notification in the outbox (.json for other systems, .eml e-mail);
  - a calendar reminder (.ics) for the next similar meal.
- **Safety cases:** a clinician summary PDF and an escalation e-mail are also written.
- **Who decided:** Ward's proposal is delivered as the system action. The human's confirmed choice is executed as
  a second action with `decided_by = user`.
- **Why:** results must leave the app in standard formats a person or another system can use.

## 7. Learning — `ward/learning.py` · `learn`, `learn_from_feedback`, `learn_from_choice`

### Personal rise model

- **Method:** ridge regression with α = 1 on standardised features: carbohydrate, fibre, protein, mean METs
  after the meal, breakfast.
- **Sign constraints:** features are multiplied by the sign the knowledge graph allows and fitted with
  non-negative coefficients. For example, carbohydrate can only raise glucose.
- **Training:** refitted every cycle once 8 or more meals are stored. Its coefficients turn a swap (e.g. −25 g
  carbohydrate, +6.9 g fibre) into an expected reduction in mg/dL.
- **Evaluation:**
  - leave-one-out error against "predict the mean": 28.4 vs 56.2 mg/dL, 29 meals;
  - one-step-ahead, each meal predicted only from earlier meals: 29.0 vs 57.9 mg/dL, 21 predictions.
- **Why ridge with constraints:** about 30 meals is far too few for flexible models. Without the sign constraint,
  early fits gave carbohydrate a negative effect, which is physiologically impossible.

### Acceptance

- **Method:** Beta(a, b) per action and meal type, starting from Beta(1, 1). Accepted → a + 1, dismissed → b + 1.
  The mean a / (a + b) is the "acceptance likelihood" criterion, and the full Beta feeds Monte Carlo.
- **Why:** the textbook Bayesian update for yes/no feedback. It works from the first answer and is readable.

### Policy

- **Method:** when the human picks a different alternative, the weights move towards the criteria on which the
  chosen alternative is better: w ← normalise(max(w + η·(u_human − u_system), 0.02)), with η = 0.2.
- **Effect:** later system proposals adapt to the person.

### Limits

- The model is associational, not causal, and comes from one person.
- The demo feedback is scripted.
- Replayed data cannot show whether the advice was followed.

## DSS — `ward/dss/`

### Normalisation and WSM

- **Min–max:** u = (x − min)/(max − min) for benefit criteria and (max − x)/(max − min) for cost criteria.
  A constant column gets 0.5.
- **Why not the lecture's ratio normalisation (x/max, min/x):** time, risk and the keep-routine benefit are
  exactly 0, where min/x is undefined.
- **WSM:** S_i = Σ_j w_j · u_ij. It is compensatory and transparent, and each term w_j·u_ij is the contribution
  shown in the chart.

### TOPSIS

- **Steps:** vector normalisation r = x / ‖x‖, weighted, then distances D⁺ and D⁻ to the ideal and anti-ideal,
  and C = D⁻ / (D⁺ + D⁻).
- **Role:** shown as a cross-check, with disagreement flagged. Over 1 000 random weight vectors it picks the same
  winner as WSM in 90 % (E1) and 83 % (E3) of cases.

### AHP

- **Weights:** pairwise judgements on the Saaty scale (1–9) are turned into weights by the row geometric mean.
- **Consistency:** λmax = mean((A·w) / w), CI = (λmax − n)/(n − 1), CR = CI / RI with RI(6) = 1.24.
- **Rule:** the weights are applied only if CR ≤ 0.10.

### Sensitivity

- **Method:** vary one weight t while the others keep their proportions. Each S_i(t) = a_i + b_i·t is a line, so
  the leader changes exactly at t* = (a_k − a_i)/(b_i − b_k).
- **Checks:** this reproduces Lecture 7's supplier example (D → A at 40.16 %), and a fine sampled sweep agrees.

### Monte Carlo (2 000 draws)

- **Expected reduction:** drawn from a triangular distribution: model estimate × (0.5, 1.0, 1.5), or the
  food-order literature range of 10–40 % of the rise.
- **Acceptance:** drawn from its Beta posterior.
- **Output:** P(best) for each alternative = the share of draws in which it ranks first under the person's
  weights. For E3, swap 0.44 against keep routine 0.31 means the recommendation is likely but not certain.

### Correctness

Lecture 7's numbers are reproduced exactly:
- WSM score of D: 0.9035;
- TOPSIS closeness of D: 0.7100;
- AHP weight of quality: 0.455, CR 0.0038;
- threshold: 40.16 %.

## What we would do with more time or data

- **Data:** more participants and a prospective study where advice is actually given.
- **Models:** a causal model of the walking effect, and learning the attention weights from outcomes.
- **People:** clinician review of the rules, and a recorded voice note from a team member instead of the
  synthetic one.
