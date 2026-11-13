---
title: "Ward 2.0 — Final Project Explanation"
subtitle: "Cognitive System with a DSS Element"
author: "Darkhan Omirbay · Yerzen Arman · Beknur Yerzhanov"
date: "Cognitive Technologies and Decision Support Systems · November 2026"
mainfont: Arial
monofont: Menlo
fontsize: 10.5pt
geometry: "margin=2.1cm"
linkcolor: black
urlcolor: blue
toc: true
toc-depth: 1
header-includes:
  - \usepackage{float}
  - \floatplacement{figure}{H}
  - \renewcommand{\arraystretch}{1.18}
---

\newpage

# 1. Summary

**Ward 2.0** is a cognitive lifestyle coach for adults with type 2 diabetes who wear a continuous glucose monitor
(CGM). It reads the person's real sensor data, activity and meal log and runs one complete cognitive cycle:

**Perception → Attention → Memory → Reasoning → Decision-making → Action → Learning**

After a meal that raised glucose, its **decision-support module (DSS)** ranks what the person could change next
time. It explains the ranking and lets the person change priorities and test what-if questions. The **final
decision stays with the person**. Ward never coaches through a safety problem: a confirmed low glucose goes to a
professional instead.

| | |
|------------|------------------------------------------------------------------|
| Data | Real CGM, activity and meal records of CGMacros participant 36: 17 115 rows, 30 logged meals, 59 meal photos |
| Cycle | 7 separate Python modules with typed input and output, joined in one pipeline (`WardSystem.run`) |
| DSS | 3–6 alternatives × 6 criteria (3 benefit, 3 cost); WSM with min–max normalisation; TOPSIS cross-check; AHP weights; exact sensitivity thresholds; Monte Carlo robustness |
| Learning | Personal glucose-rise model (sign-constrained ridge regression), Beta–Bernoulli acceptance, policy-weight update from human overrides |
| Interface | Streamlit: a 7-step stepper, one tab per function, the DSS panel and an evaluation page |
| Quality | 5/5 scenarios correct; one-step-ahead prediction error 29.0 vs 57.9 mg/dL for the mean; the Lecture 7 example reproduced exactly; 40 automated tests; clean installs on Python 3.11–3.14.0 |

The rest of this document explains:
- what the exam requires;
- what we built and why;
- the theory behind every function and the DSS;
- how the system behaves on its five scenarios;
- how we evaluated it, and its limits.

# 2. The assignment

## 2.1 What the exam asks for

The final project is a **cognitive system for an applied problem of our choice** that implements the full cycle
Perception → Attention → Memory → Reasoning → Decision-making → Action → Learning and contains a **mandatory
interactive DSS element**.

**The DSS must:**
- offer at least 3 alternatives and at least 3 criteria;
- let the user change the criterion weights;
- use an explicit decision model;
- give a ranked recommendation with an explanation;
- provide what-if or sensitivity analysis;
- leave the final decision to the human.

A single machine-learning prediction is not a DSS.

**Implementation rule.** Each cognitive function must be a separate module (file, class or function) with a clear
input and output, and its result must be visible in the interface. One large-language-model prompt that imitates
all functions does not count. Libraries may be used if we explain what each module does.

**Deliverables:**
- a PDF presentation of at most 10 slides;
- a live Streamlit interface;
- a zip with the source code, README, `requirements.txt` and test data.

**Defense:** a 5-minute talk on the PDF, a 2-minute live demo on our own computer, and 3 minutes of questions. Time
limits are hard, and anything not shown in time is not graded.

## 2.2 How it is graded (100 points)

**Part A — technical implementation (40).**

| Criteria | Points | What earns full marks |
|------------------------------|--------:|----------------------------------------------------------|
| T1–T7: the seven functions | 7 × 3 | A separate working module, a justified method, visible in the UI, used by the following stages |
| D1 Alternatives and criteria | 2 | At least 3 alternatives and 3 criteria, benefit/cost types, weights set by the user |
| D2 Decision model | 3 | An explicit model, implemented correctly and justified |
| D3 Recommendation and ranking | 2 | A final ranking and one clearly stated recommendation |
| D4 Explainability | 1 | Why this alternative: contributions of criteria, comparison with the runners-up |
| D5 What-if / sensitivity | 2 | Changing weights or parameters changes the ranking immediately |
| E1 Single cognitive cycle | 3 | One pipeline; one scenario passes every stage |
| E2 Reproducibility | 2 | README, requirements, test data; `streamlit run` works on a clean machine |
| Q Defense | 4 | Precise answers about code, methods and limitations |

Without a DSS, Part A is capped at 20.

**Part B — PDF presentation (40):**
- the criteria: P1 problem, user, decision (5); P2 architecture (7); P3 the seven functions (8); P4 the DSS (6);
  P5 results, limits, ethics (4); P6 visual style (6); P7 timing and delivery (4);
- at most 10 slides, with −4 points per extra slide;
- full P6 marks need about 30 words or fewer, text of at least 18 pt and a visual on every slide.

**Part C — Streamlit (20):** U1 launch and stability (4); U2 input and interaction (3); U3 visibility of the cycle (4);
U4 DSS interface (4); U5 clarity (3); U6 the 2-minute demo path (2).

## 2.3 What we delivered

| Deliverable | Where |
|--------------------------------------------|---------------------------------------------------|
| Source code with tests (git repository) | `final_exam/ward-final/` |
| Submission zip (code, README, requirements, test data) | `final_exam/` · `Ward2_Final_Omirbay_Arman_Yerzhanov.zip` |
| PDF presentation (10 slides) and editable .pptx with speaker notes | `final_exam/` · `Ward2_Final_Presentation.pdf`, `.pptx` |
| Defense pack: talk script, 2-minute demo script, Q&A bank, checklists | `final_exam/` · `Ward2_Defense_Pack.html`, `.md` |
| Grading map, method choices, reproducibility log | `ward-final/docs/` |
| This explanation | `final_exam/` · `Ward2_Final_Project_Explanation.pdf` |

# 3. Problem, user and decision

**User.** An adult with type 2 diabetes, not on insulin, who wears a CGM.

**Problem.** Large glucose rises after meals are common and modifiable through behaviour. Generic advice ("walk
more", "eat less starch") is often ignored because it does not fit the person's routine, constraints or results.

**Decision.** After a meal that raised glucose, which change should the person make next time? The options are:
- an easy 20-minute walk after the meal;
- swap the refined starch for a healthier alternative;
- eat vegetables and protein first and the starch last;
- a smaller starch portion;
- water instead of a sugary drink;
- keep the routine.

**Safety.** A confirmed low glucose is never coached; it escalates to a professional. An unverified low asks for a
fingerstick check. Ward gives no medication or insulin advice.

![Real CGM data for scenario E1: after a burrito lunch, glucose rises by 119 mg/dL and stays above 180 mg/dL for 80 minutes.](figures/cgm_spike.png){width=78%}

**Data.** CGMacros (PhysioNet, CC BY-NC-SA 4.0), participant 36:
- 17 115 rows from 29 March to 10 April 2022;
- two CGM sensors (Dexcom G6 and FreeStyle Libre Pro), heart rate and METs;
- 30 logged meals with carbohydrate, protein, fat and fibre, and 59 meal photos.

What we wrote ourselves:
- the meal notes, sleep hours and feedback for the five demo scenarios;
- an approximate nutrient table;
- the time and effort ratings of the actions, which are editable in the UI.

One voice note is synthesised with text-to-speech.

# 4. Architecture: one cognitive cycle

![The cognitive cycle of Ward 2.0. Each box is a separate module and shows the output it passes on. The DSS sits next to Decision-making, and the human's choice goes to Action. Learning updates what Memory gives the next cycle.](figures/architecture.png){width=100%}

The whole cycle is one function call. Each stage takes the previous stage's result object, which keeps a reference
to its own input, so one scenario provably passes every stage (requirement E1):

```python
perception = perceive(raw, replay)            # 1 Perception
attention  = attend(perception)               # 2 Attention
memory     = remember(attention, store)       # 3 Memory
reasoning  = reason(memory, kb)               # 4 Reasoning
decision   = decide(reasoning, state)         # 5 Decision-making (+ DSS)
action     = act(decision, context)           # 6 Action
learning   = learn(action, store)             # 7 Learning  -> stored for the next cycle
```

| # | Function | Module · entry point | Input → output | Used next by |
|--|-------------|------------------------|------------------------------------------|----------------|
| 1 | Perception | `perception.py` · `perceive` | `RawInput` → `PerceptionResult` | Attention |
| 2 | Attention | `attention.py` · `attend` | `PerceptionResult` → `AttentionResult` | Memory, Reasoning |
| 3 | Memory | `memory.py` · `remember` | `AttentionResult` → `MemoryResult` | Reasoning, Learning |
| 4 | Reasoning | `reasoning.py` · `reason` | `MemoryResult` → `ReasoningResult` | Decision-making |
| 5 | Decision-making | `decision.py` · `decide` | `ReasoningResult` + learned state → `DecisionResult` | Action, DSS panel |
| 6 | Action | `action.py` · `act` | `DecisionResult` (+ human choice) → `ActionResult` | Learning |
| 7 | Learning | `learning.py` · `learn` | `ActionResult` (+ feedback) → `LearningResult` | the next cycle |

**Design decisions:**
- **No language model.** Every function is explicit, testable code.
- **Safety first.** Safety rules run before any lifestyle reasoning.
- **Continuity.** Before analysing a moment, Ward silently replays the meals it has not processed yet ("catch-up"),
  like a device syncing missed data, including any note the person logged with a meal.
- **Visibility.** The Streamlit UI shows every stage in a stepper and in its own tab, each with its input → output
  contract and a "Method & why" note.

![The stepper: one scenario (E1) through all seven stages, each card showing that module's output and run time.](figures/stepper.png){width=100%}

# 5. The seven cognitive functions

Each subsection gives the theory from the course, what Ward does, why we chose that method, and how the result is
used by the next stage.

## 5.1 Perception — from raw signals to features

**Theory.** Perception turns raw input into a representation the rest of the system can use: it cleans signals,
extracts features and attaches quality information (Lecture 2). A multimodal system combines several sources;
here these are a sensor table, text, an image and audio.

**What Ward does.**

- **Cleaning.** Both CGM sensors are resampled to 5 minutes and implausible values are removed. Gaps of 15 minutes
  or less are interpolated; longer gaps stay empty.
- **Calibration.** The backup sensor is calibrated to the primary one with a rolling 24-hour median offset, using
  past data only: $g^{\text{Libre}}_{\text{cal}}(t) = g^{\text{Libre}}(t) + \operatorname{median}_{24\,h}\big(g^{\text{Dexcom}} - g^{\text{Libre}}\big)$.
- **Agreement.** The sensors agree when they are within 20 mg/dL below 100 mg/dL, or within 20 % above it (the
  "20/20 rule").
- **Data quality.** $q = \text{completeness}\times\big(0.5 + 0.5\times\text{agreement}\big)$, with flags explaining
  every problem.
- **Meal-response features**, for a meal at $t_0$:
  - baseline $b$ = median glucose in the 30 min before the meal;
  - peak = maximum in the 120 min after it;
  - rise $\Delta = \text{peak} - b$;
  - minutes above 180 mg/dL;
  - time to peak;
  - fastest rate of rise;
  - incremental area $\text{iAUC} = \int_{t_0}^{t_0+2h}\max(0,\, g(t) - b)\,dt$;
  - mean activity (METs) after the meal.
- **Text.** Rule-based NLP with tokenisation, plural normalisation, a multi-word food lexicon and negation ("no rice"
  is not counted).
- **Photo and voice (optional).** A Vision Transformer fine-tuned on Food-101 and Whisper tiny. Without them, the
  meal text and the voice-note transcript are used.

**Why.** Real sensor data has gaps and drift. Keeping a quality score, instead of silently "fixing" data, lets
later stages refuse to act on bad data: the confidence gate in Reasoning. Rules for text are transparent and run
offline.

![Perception tab: features and the cleaned CGM signal (dark interface). The orange line marks the meal; the band is the 70–180 mg/dL target range.](figures/perception.png){width=100%}

## 5.2 Attention — what matters now

**Theory.** Attention selects the information relevant to the current goal and suppresses the rest (Lecture 2).
**Salience** combines bottom-up signals (how unusual or intense something is) with top-down relevance (how
important it is for the task). A threshold turns scores into a selection.

**What Ward does.** Every perceived item gets an importance score in [0, 1]. For a meal response it is a weighted
sum of named parts:

$$
\text{score} = 0.30\,s_{\text{rise}} + 0.20\,s_{\text{peak}} + 0.15\,s_{\text{time}>180} + 0.10\,s_{\text{speed}} + 0.15\,s_{\text{deviation}} + 0.10\,s_{\text{no activity}}
$$

- **Deviation from the usual.** The robust z-score $z = (\Delta - \operatorname{median})/(1.4826\,\text{MAD})$ over
  the person's earlier meals of the same type.
- **Novelty.** An **Isolation Forest** over the person's meal responses flags unusual ones. It isolates points by
  random splits; anomalies need fewer splits, and its score is $s(x) = 2^{-E[h(x)]/c(n)}$ (Liu et al., 2008).
- **Safety items** have fixed top priority: a confirmed low scores 1.00 and symptoms 0.90. An item explained as a
  sensor artefact scores 0.10.
- **Threshold.** Items under 0.40 are ignored, and the threshold is a UI slider.
- **Confidence gate.** A selected item with low confidence goes to "needs confirmation".

**Used by.** Memory retrieves history for the focus item. Reasoning builds its facts **only** from selected items,
so raising the threshold changes the conclusion: a test checks that at 0.95 the E3 meal is ignored and the state
becomes "stable".

![Attention in scenario E4 (night): a low confirmed by both sensors and the reported symptoms pass the threshold; a false low seen only by the backup sensor scores 0.10 and is ignored.](figures/attention_e4.png){width=100%}

## 5.3 Memory — what Ward remembers

**Theory.** Cognitive architectures separate **working memory**, the short-lived context of the current task, from
**long-term memory**: episodes, facts and preferences that persist and are retrieved by relevance (Lectures 2–3).
Memory only matters if what is stored **changes later behaviour**.

**What Ward does.**

- **Working memory:** the last 3 hours of readings (36 readings), the selected items and a session log.
- **Long-term memory** is SQLite (via SQLAlchemy), with these tables:
  - meal events, recommendations, decisions and feedback;
  - preferences, including barriers such as "walking: after lunch at work";
  - learned parameters and a learning log.
- **Retrieval for each cycle:**
  - barriers;
  - the feedback history per action;
  - the full meal log, which is the training data for Learning;
  - stable meals of the same type (rise below the stable threshold), which are personal evidence;
  - similar meals (±25 g carbohydrate).
- **Privacy:** e-mail addresses and phone numbers are removed from notes, photo paths are stored only with consent,
  and **Forget memory** deletes everything.

**Proof that it matters.** The same E3 input without long-term memory:
- allows the walk, because the stored barrier is gone;
- has no personal evidence (0 instead of 3.25);
- has no personal model, so it uses a generic estimate;
- proposes a different swap plan.

![Memory tab: what was retrieved for E3 (barrier, feedback history, stable lunches) and the same input with and without long-term memory.](figures/memory.png){width=100%}

## 5.4 Reasoning — rules over a knowledge graph

**Theory.** Knowledge can be represented as a **graph of typed triples**, such as (white rice, belongs_to, refined
starch), and as **production rules**: IF conditions THEN conclusion (Lecture 3). **Forward chaining** starts from
known facts and applies rules until nothing new can be derived. It is data-driven and leaves a trace of every
step, which makes conclusions explainable (Lectures 3, 4, 9). Backward chaining instead starts from a hypothesis
and looks for the facts that would prove it.

**What Ward does.** Its knowledge graph (networkx, 74 nodes, 86 edges) links:
- dishes → components → food groups → nutrients → glucose states → actions;
- barriers that block actions;
- healthier alternatives for each food.

Twelve rules run by forward chaining. Each fires at most once and is recorded with the reason it fired:

| Rule | IF | THEN |
|--------------------------|----------------------------------------|----------------------------------------|
| R1 Symptom interpretation | a symptom is reported (and selected) | infer the glucose state it indicates (graph) |
| R2 Hypoglycaemia safety | low confirmed by both sensors, or hypo symptoms with glucose < 80 | state = hypoglycaemia: safety alert, block coaching |
| R3 Unverified low | primary sensor offline and backup < 70 | state = unverified low: fingerstick check |
| R4 Confidence gate | focus confidence < 0.6 | no autonomous coaching; ask for data |
| R5 Post-meal spike | meal selected and rise ≥ spike threshold or peak ≥ 180 | state = post-meal spike |
| R6 Stable response | rise < stable threshold, or meal ignored by Attention | state = stable response |
| R7 Carbohydrate attribution | a food is rich in fast carbohydrate (graph path) | mark it as a contributor |
| R8 Candidate actions | spike or stable meal | alternatives = actions that reduce the spike, plus keep routine |
| R9 Barriers and history | a stored barrier applies to this meal's context | the action is blocked (a constraint) |
| R10 Personal evidence | earlier stable meals of the same type contain the change | evidence score per action |
| R11 Walking safety | glucose < 100 mg/dL and falling | risk for the walk |
| R12 No change needed | stable and nothing safety-related | expect keep routine |

**Why rules.** Every conclusion has a visible reason, safety rules come first, and each rule can be tested on its
own. A Bayesian network was rejected: with one person's data there is too little to estimate its probability
tables.

![Reasoning tab: the inference trace for E1 and what is handed to Decision-making.](figures/reasoning.png){width=100%}

![The knowledge graph: in red, the path behind the decision (burrito → white rice / flour tortilla → refined starch → fast carbohydrate → post-meal spike, which food order reduces).](figures/kg.png){width=100%}

## 5.5 Decision-making — Ward's own choice

**Theory.** A decision chooses one action among alternatives according to criteria and preferences. It is not a
prediction (Lectures 6, 9). Hard **constraints are applied before ranking**, so that a high score cannot
compensate for an unacceptable option (Lecture 7).

**What Ward does.**
1. **Safety gate.** Hypoglycaemia → safety alert and professional review; unverified low → fingerstick check; low
   confidence → request more data. No lifestyle ranking takes place in these cases.
2. **Otherwise** Ward builds the decision matrix (Section 6) and ranks it by WSM with its **policy weights**. The top
   alternative is Ward's own proposal; "keep routine" means no action.
3. The `DecisionResult` keeps the exact learned state it used. The DSS panel re-ranks with that state, so the
   system's proposal and the human's view show the same numbers.

**The difference from the DSS.** Decision-making is the **system's** choice, made with its policy weights. The DSS is
the **human's** interactive layer on the same matrix: their weights, their what-if questions, their final
confirmation.

## 5.6 Action — results leave the system

**Theory.** Action changes the environment or informs someone; a cognitive system's output must reach the person in
a usable form, and critical cases must escalate to a human (Lectures 5, 9: human-in-the-loop).

**What Ward does.** Each cycle Ward:
- delivers a coaching message;
- writes a **PDF report**;
- stores recommendation and decision records in the database;
- puts a notification in an **outbox** (.json for other systems and an .eml e-mail);
- creates a **calendar reminder** (.ics) for the next similar meal.

In safety cases it also writes a clinician summary PDF and an escalation e-mail. The human's confirmed choice is
executed as a separate action with `decided_by = user`.

![Action tab for E3: the message and the files written (PDF report, outbox, e-mail, calendar).](figures/action.png){width=100%}

## 5.7 Learning — Ward improves

**Theory.** Learning means changing parameters from data or feedback so that later behaviour improves (Lecture 2).
With very little data, simple models need **regularisation** and **prior knowledge**. Bayesian updating combines a
prior with observations. A model must be evaluated on data it has not seen.

Ward learns three things, all stored in long-term memory and used by the next decision.

**(1) Personal glucose-rise model.**
- **The model.** A ridge regression predicts the person's post-meal rise from carbohydrate, fibre, protein (g),
  activity after the meal (METs) and breakfast (yes/no):
  $$
  \hat\beta = \arg\min_\beta \;\|y - X\beta\|^2 + \alpha\|\beta\|^2,\qquad \alpha = 1 \text{ (standardised features)}.
  $$
- **Sign constraints.** The coefficient signs follow the knowledge graph: carbohydrate and breakfast can only raise
  the rise; fibre, protein and activity can only lower it. Ward fits non-negative coefficients on sign-oriented
  features $\tilde x_j = s_j x_j$ and sets $\beta_j = s_j\tilde\beta_j$.
- **Why the constraints.** Without them, the first fits on a handful of meals gave carbohydrate a *negative* effect,
  which is physiologically impossible.
- **Training.** The model is refitted after every meal once 8 meals are stored.
- **How it is used.** Its coefficients turn a swap, for example −25 g carbohydrate and +6.9 g fibre, into an
  expected reduction in mg/dL.
- **Evaluation.**
  - Leave-one-out error: 28.4 vs 56.2 mg/dL for "predict the mean", over 29 meals.
  - One-step-ahead, where each meal is predicted only from earlier meals: 29.0 vs 57.9 mg/dL over 21 predictions.

**(2) Acceptance (Beta–Bernoulli).**
- For each action and meal type, the probability that the person accepts it has a Beta prior, Beta(1, 1).
- Feedback updates it conjugately: accepted → $a+1$, dismissed → $b+1$.
- The posterior mean $a/(a+b)$ is the "acceptance" criterion, and the full posterior feeds Monte Carlo.
- Example: after the E1 dismissal, food order after lunch moved from Beta(1, 1) = 0.50 to Beta(1, 2) = 0.33.

**(3) Decision policy.**
- When the person chooses a different option than Ward proposed, Ward's weights move towards the criteria on which
  the chosen option was better:
  $$
  w \leftarrow \operatorname{normalise}\big(\max(w + \eta\,(u_{\text{human}} - u_{\text{system}}),\; 0.02)\big),\qquad \eta = 0.2 .
  $$
- Agreement leaves the policy unchanged.

![Learning: the one-step-ahead error of the personal model falls below the "predict the mean" baseline as meals accumulate (running mean absolute error).](figures/learning_curve.png){width=66%}

![Learning tab: the model retrained this cycle (coefficients before and after) and its improvement over time.](figures/learning.png){width=100%}

# 6. The DSS element

## 6.1 Theory: multicriteria decision analysis

A multicriteria DSS has three ingredients (Lectures 6–7):
- a **decision matrix** $x_{ij}$ (alternative $i$, criterion $j$);
- criterion **weights** $w_j$ with $\sum_j w_j = 1$;
- criterion **types**: benefit (more is better) or cost (less is better).

It **normalises** the criteria to a common scale, **aggregates** them into one score and **ranks** the alternatives.
Hard constraints remove infeasible alternatives first. The result is only valid under the stated weights,
normalisation and data, so a good DSS also shows **why** it ranks as it does and **how robust** the ranking is.

## 6.2 Ward's alternatives and criteria

The alternatives come from Reasoning (R8): 3–6 per meal, always including the status quo "keep routine".
Alternatives blocked by a stored barrier (R9) stay visible with the reason, and a what-if checkbox can lift the
block.

| Criterion | Type | Unit | Where the value comes from |
|----------------------|:----------:|--------|--------------------------------------------------------|
| Expected glucose reduction | benefit ↑ | mg/dL | Learning: personal rise model × nutrient change; food order uses a literature prior |
| Acceptance likelihood | benefit ↑ | 0–1 | Learning: Beta posterior from the person's feedback |
| Personal evidence | benefit ↑ | 0–1 | Memory → Reasoning R10: earlier stable meals that contain the change |
| Extra time | cost ↓ | min | Action catalogue (editable in the UI) |
| Effort | cost ↓ | 0–10 | Action catalogue rating (editable in the UI) |
| Safety risk | cost ↓ | 0–1 | Reasoning R11: walking while glucose is low and falling |

The food-order effect is a literature prior: it removes 10–40 % of the rise, 25 % most likely. Shukla et al. (2015)
measured 29 / 37 / 17 % lower glucose at 30 / 60 / 120 minutes, in a study with n = 11.

## 6.3 Normalisation and the weighted sum model (WSM)

Ward uses **min–max** normalisation:
$$
u_{ij} = \frac{x_{ij} - \min_i x_{ij}}{\max_i x_{ij} - \min_i x_{ij}}\ \ \text{(benefit)},\qquad
u_{ij} = \frac{\max_i x_{ij} - x_{ij}}{\max_i x_{ij} - \min_i x_{ij}}\ \ \text{(cost)},
$$
and a constant column gets $u = 0.5$. The **WSM** score is
$$
S_i = \sum_j w_j\,u_{ij},
$$
and each term $w_j u_{ij}$ is that criterion's **contribution**, which is exactly what the explanation shows.

**Why min–max and not the lecture's ratio normalisation** ($x/\max$ for benefits, $\min/x$ for costs)? Several of
Ward's criteria are exactly 0: no extra time, no risk, no reduction for "keep routine". There $\min/x$ is undefined.
WSM is transparent and compensatory, and its contributions explain the result directly.

## 6.4 Worked example: scenario E3

E3 is a repeat high-carbohydrate lunch, four days after the person dismissed the walk ("I can't walk after lunch,
I'm at work"). The walk is therefore blocked by memory and four alternatives are ranked. Ward's policy weights are
0.30, 0.20, 0.15, 0.10, 0.15 and 0.10.

| Alternative | reduction ↑ | acceptance ↑ | evidence ↑ | time ↓ | effort ↓ | risk ↓ |
|------------------------------------------|----------:|-----------:|----------:|------:|-------:|-----:|
| Swap the starch (beans for white rice) | 31.7 | 0.50 | 0.25 | 0 | 5 | 0 |
| Keep routine | 0.0 | 0.50 | 1.00 | 0 | 0 | 0 |
| Smaller starch portion | 6.2 | 0.50 | 1.00 | 0 | 4 | 0 |
| Food order | 20.4 | 0.33 | 0.00 | 0 | 2 | 0 |

The min–max utilities give:
- **reduction:** swap 1, keep 0, smaller 0.196 (6.2 / 31.7), food order 0.644;
- **acceptance:** 1, 1, 1, 0;
- **evidence:** 0.25, 1, 1, 0;
- **time and risk:** constant, so 0.5 for every alternative;
- **effort:** cost, (5 − x)/5, so 0, 1, 0.2, 0.6.

The weighted sums are:
$$
\begin{aligned}
S_{\text{swap}} &= 0.30(1) + 0.20(1) + 0.15(0.25) + 0.10(0.5) + 0.15(0) + 0.10(0.5) = \mathbf{0.6375}\\
S_{\text{keep}} &= 0 + 0.20 + 0.15 + 0.05 + 0.15 + 0.05 = 0.600\\
S_{\text{smaller}} &= 0.30(0.196) + 0.20 + 0.15 + 0.05 + 0.15(0.2) + 0.05 = 0.539\\
S_{\text{food order}} &= 0.30(0.644) + 0 + 0 + 0.05 + 0.15(0.6) + 0.05 = 0.383
\end{aligned}
$$

**Recommendation:** swap the refined starch, beans instead of white rice, which the person's own stable meals
support. It beats "keep routine" by 0.04, mainly through the expected reduction, although keep routine is better
on effort and evidence. This is the sentence the DSS generates.

![The DSS panel for E3: weights (sliders, presets, AHP), the recommendation with its explanation, criterion contributions and why the runners-up lost.](figures/dss.png){width=100%}

![The ranking table: raw criterion values, WSM score and the TOPSIS cross-check.](figures/ranking.png){width=100%}

## 6.5 TOPSIS cross-check

TOPSIS (Hwang & Yoon, 1981; Lecture 7) proceeds in five steps:
1. vector-normalise each column: $r_{ij} = x_{ij}/\sqrt{\sum_i x_{ij}^2}$;
2. weight it: $v_{ij} = w_j r_{ij}$;
3. take the ideal point $A^+$ (the best value of each criterion) and the anti-ideal $A^-$;
4. measure the Euclidean distances $D_i^{+}$ and $D_i^{-}$;
5. compute the closeness $C_i = D_i^-/(D_i^+ + D_i^-)$.

Ward shows the TOPSIS score next to WSM and flags any disagreement on the winner. Over 1 000 random weight vectors,
WSM and TOPSIS pick the same winner in 90 % (E1) and 83 % (E3) of cases.

## 6.6 AHP for weights

Choosing six numbers directly is hard, so the DSS offers the **Analytic Hierarchy Process** (Saaty, 1980).

- **Judgements.** The person compares criteria pairwise on the Saaty scale (1 equal … 9 extreme), which gives a
  reciprocal matrix $A$.
- **Weights.** The **row geometric means**, normalised to sum to 1.
- **Consistency.** It is checked with
  $$
  \lambda_{\max} = \operatorname{mean}_i \frac{(Aw)_i}{w_i},\qquad CI = \frac{\lambda_{\max} - n}{n - 1},\qquad CR = \frac{CI}{RI},
  $$
  where $RI(6) = 1.24$. The weights are applied only if $CR \le 0.10$.
- **A low CR** means the judgements are internally consistent, not that they are "right".

## 6.7 Sensitivity: exact leader-change thresholds

When one criterion's weight $t$ changes while the other weights keep their proportions, every WSM score is a
**straight line** in $t$: $S_i(t) = a_i + b_i t$. The leader therefore changes exactly where two lines cross:
$$
t^* = \frac{a_k - a_i}{b_i - b_k}.
$$
Ward computes these intersections exactly, as in Lecture 7's 40.16 % example, and draws the lines.

For E3 and the weight on expected reduction:
$$
S_{\text{swap}}(t) = 0.482(1 - t) + t,\qquad S_{\text{keep}}(t) = 0.857(1 - t),\qquad t^* = 0.273 .
$$
Below 27 %, keep routine wins; at the current 30 %, the swap wins. The margin is small, and the DSS says so.

![Sensitivity (left): WSM lines as the weight of expected reduction varies, with the current weight dashed. Robustness (right): Monte Carlo probability of ranking first.](figures/sensitivity.png){width=100%}

## 6.8 Monte Carlo robustness

**Inputs.** Two inputs are uncertain, so Ward simulates 2 000 draws:
- the **expected reduction**, from a triangular distribution with the model estimate ×(0.5, 1.0, 1.5), or the
  food-order literature range;
- the **acceptance**, from its Beta posterior.

**Output.** P(best) is the share of draws in which each alternative ranks first under the person's weights. For E3,
swap 0.44, keep routine 0.31, smaller portion 0.14 and food order 0.11. The swap is the most likely winner but not a
certain one: an honest signal to the person.

## 6.9 The human decides

The person:
- sets the weights with sliders, presets or AHP;
- edits the time and effort ratings;
- lifts constraints ("allow the walk anyway") or adds a time limit;
- sees the ranking and its explanation immediately.

Then they **choose any alternative** and confirm it. Action executes the choice and records `decided_by = user`. If
it differs from Ward's proposal, Learning moves Ward's policy weights (Section 5.7). This closes the loop between the
DSS and the cognitive cycle.

![The final step: the person chooses and confirms; Ward supports the decision but does not make it.](figures/decide.png){width=95%}

# 7. Walkthrough: five scenarios

| Scenario | Situation | Ward's reasoning | Decision |
|------|-------------------------------|----------------------------------|-------------------------------|
| E1 | Burrito with white rice, sedentary afternoon: +119 mg/dL, peak 230 | Post-meal spike; 5 alternatives; the personal model has not yet learned a carbohydrate effect | Coaching: **food order** (WSM 0.64; keep routine 0.55) |
| E2 | Salad bowl with black beans, no rice or tortilla: −14 mg/dL | Stable response (R6, R12) | **No action**: keep routine |
| E3 | Burrito with white rice again (photo and voice note): +82 mg/dL | Walk blocked by the stored barrier (R9); the model has learned; E2's beans are personal evidence | Coaching: **swap** beans for white rice (≈32 mg/dL lower) |
| E4 | Night: low confirmed by both sensors for 40 min (min 60); "woke up sweaty and shaky" | Hypoglycaemia (R2); a Libre-only false low is ignored by Attention | **Safety alert** and professional review; DSS paused |
| E5 | Main sensor offline; backup reads 59 (≈92 after calibration) | Unverified low (R3) | **Fingerstick check**; DSS paused |

**The learning story (E1 → E3).**
1. At E1, Ward proposes food order.
2. The person dismisses it: "Eating the rice last is hard when it is all wrapped in a burrito, and I can't walk
   after lunch, I'm at work."
3. Memory stores the walking barrier "after lunch at work", and Learning lowers food order's acceptance to 0.33.
4. Between E1 and E3, Ward processes more meals, including the E2 salad bowl with beans, which kept glucose stable.
   The rise model learns a positive carbohydrate effect.
5. At E3, the walk is blocked, food order has lower acceptance, and the swap "beans instead of white rice — it worked
   for you before" ranks first.
6. With the model as it was at E1, the same E3 lunch would be ranked "keep routine". The learned model is what
   changes the advice.

# 8. Evaluation

All numbers are recomputed by `ward/evaluation.py` on a fresh temporary memory. The app shows them on its Results
page.

| Check | Method | Result |
|--------------------|----------------------------------------------|------------------------------------|
| Scenario suite | E1–E5 must reach the expected decision | **5 / 5** |
| Personal rise model | One-step-ahead: each meal predicted only from earlier meals | MAE **29.0** vs 57.9 mg/dL for the mean (21 predictions) |
| | Leave-one-out on all 29 plausible meals | 28.4 vs 56.2 mg/dL |
| DSS correctness | Lecture 7 supplier example | **6 / 6** values match |
| DSS robustness | WSM vs TOPSIS winner over 1 000 random weight vectors | 90 % (E1), 83 % (E3) agreement |
| | Monte Carlo P(best), E3 | swap 0.44, keep 0.31, smaller 0.14, food order 0.11 |
| Learning effect | E3 ranked with the E1-era model | keep routine (vs swap with the learned model) |
| Memory effect | E3 without long-term memory | walk allowed, evidence 0, different swap plan |
| Speed | Per cycle on a laptop | 0.2–0.6 s |
| Software | Automated tests (stages, DSS, UI via Streamlit AppTest) | 40 passed |

**Lecture 7 reproduced.**

| Check | Lecture | Ward |
|---|---:|---:|
| WSM score of supplier D (ratio normalisation, equal weights) | 0.9035 | 0.9035 |
| TOPSIS closeness of D | 0.7100 | 0.7100 |
| AHP weight of quality | 0.4550 | 0.4550 |
| AHP consistency ratio | 0.00384 | 0.00384 |
| Leader change D → A (reliability weight), exact | 40.16 % | 40.16 % |
| The same, sampled sweep | 40.16 % | 40.16 % |

# 9. Implementation and reproducibility

| Part | Technology |
|---|---|
| Language | Python 3.11 or newer (tested on 3.11, 3.12, 3.13, 3.14.0) |
| Interface | Streamlit 1.67 (dark theme), Altair charts |
| Data and models | pandas, NumPy, scikit-learn (Isolation Forest, ridge), networkx (knowledge graph) |
| Memory | SQLite through SQLAlchemy |
| Reports | matplotlib (charts and PDF reports), e-mail and iCalendar formats |
| Optional | PyTorch + Transformers (ViT Food-101, Whisper tiny), `requirements-ml.txt` |

**Project structure.**
- `app.py` is the interface.
- `ward/` holds one module per function, plus `dss/` (criteria, MCDA methods, explanation), `pipeline.py`
  (`WardSystem.run`) and `evaluation.py`.
- `data/` holds the CGMacros participant, the demo scenarios, the action catalogue and nutrient table, and a CGM
  upload template.
- `tests/` holds 40 tests.
- `docs/` holds the grading map, method choices and the reproducibility log.

**Running it:**

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py             # then open http://localhost:8501
```

**Clean-machine test (E2).** We tested the submission zip itself:
1. unzip it into an empty folder;
2. create a new virtual environment and install with plain pip;
3. run all 40 tests;
4. start the app and drive the demo path in Chrome.

This was repeated on Python 3.11, 3.12, 3.13 and 3.14.0 with no edits. Python 3.14.1 has a known CPython bug that
breaks the networkx library, so the app shows a clear message instead of failing.

# 10. Limitations, risks and ethics

- **One participant, about 30 meals.** The personal model is **associational, not causal**. The walking effect is
  estimated from observed activity, not from an experiment.
- **Replayed data.** The recording cannot react to the advice, and the demo feedback is scripted.
- **Judgement inputs.** The effort and time ratings are our judgement (editable), and the food-order effect is a
  small-study prior.
- **Bias.**
  - The model is fitted to one person.
  - The food lexicon is English.
  - The photo model was trained on restaurant dishes (Food-101).
- **Not a medical device.** Safety rules run first, lows escalate to a professional, and there is no medication or
  insulin advice.
- **Privacy.**
  - Data stays local.
  - Contact details are removed from notes.
  - Media are stored only with consent.
  - Memory can be deleted.
- **Human responsibility.** Ward recommends; the person decides and stays responsible. Who decided is recorded with
  every action.

# 11. How the project meets the grading criteria

| Criterion | Evidence |
|----------|----------------------------------------------------------------------|
| T1–T7 | Seven modules (Section 4), each with a tab, a "Method & why" note, tests and downstream use (Section 5) |
| D1 | 3–6 alternatives × 6 criteria with types and sources; weight sliders, presets, AHP (6.2, 6.6) |
| D2 | WSM with justified min–max normalisation, TOPSIS, AHP, Monte Carlo; Lecture 7 reproduced (6.3–6.8, 8) |
| D3 | Ranking table, chart and one recommendation card (6.4) |
| D4 | Contribution of each criterion, the runner-up comparison and a generated sentence (6.4) |
| D5 | Live weights, ratings, constraints; exact thresholds; Monte Carlo (6.7, 6.8) |
| E1 | `WardSystem.run` and the stepper; one scenario through all stages (4) |
| E2 | README, requirements, test data; the clean-install test on four Python versions (9) |
| P1–P7 | 10 slides in the recommended structure, at most 32 words and at least 18 pt each, speaker notes about 4:35 |
| U1–U6 | Live app with no errors (UI tests), own data and parameters, 7 tabs, DSS panel, a 2-minute demo path |

# 12. Glossary

| Term | Meaning |
|----------------------|------------------------------------------------------------|
| CGM | Continuous glucose monitor: a sensor measuring glucose every few minutes |
| iAUC | Incremental area under the glucose curve above the pre-meal baseline |
| METs | Metabolic equivalents: activity intensity (1 = rest, about 3.3 = easy walking) |
| Salience | How strongly an item deserves attention now |
| Isolation Forest | Anomaly detector that isolates points with random splits; anomalies need fewer splits |
| Forward chaining | Rule inference from known facts towards conclusions |
| Knowledge graph | Entities connected by typed relations (triples) |
| Ridge regression | Linear regression with an L2 penalty that shrinks coefficients |
| Beta–Bernoulli | Bayesian model of a yes/no probability; feedback updates Beta(a, b) |
| MCDA / MCDM | Multicriteria decision analysis / making |
| WSM | Weighted sum model: $S_i = \sum_j w_j u_{ij}$ |
| TOPSIS | Ranking by closeness to the ideal and distance from the anti-ideal |
| AHP, CR | Analytic Hierarchy Process; consistency ratio (accept if ≤ 0.10) |
| Sensitivity threshold | The weight at which the leading alternative changes |
| Monte Carlo | Repeated random simulation to estimate the distribution of outcomes |
| Human-in-the-loop | The system proposes; a person checks, decides and is responsible |

# References

- Battelino, T., et al. (2019). Clinical targets for continuous glucose monitoring data interpretation:
  recommendations from the international consensus on time in range. *Diabetes Care, 42*(8), 1593–1603.
- Das, A., Kerr, D., Glantz, N., Bevier, W., Santiago, R., Gutierrez-Osuna, R., & Mortazavi, B. J. (2025). CGMacros:
  a pilot scientific dataset for personalized nutrition and diet monitoring. *Scientific Data, 12*, 1557. Dataset:
  PhysioNet, https://doi.org/10.13026/3z8q-x658 (CC BY-NC-SA 4.0).
- Dosovitskiy, A., et al. (2021). An image is worth 16×16 words: transformers for image recognition at scale. *ICLR*.
- Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: biased estimation for nonorthogonal problems.
  *Technometrics, 12*(1), 55–67.
- Hwang, C.-L., & Yoon, K. (1981). *Multiple Attribute Decision Making: Methods and Applications.* Springer.
- Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation forest. *IEEE International Conference on Data Mining*,
  413–422.
- Radford, A., et al. (2023). Robust speech recognition via large-scale weak supervision. *ICML*.
- Saaty, T. L. (1980). *The Analytic Hierarchy Process.* McGraw-Hill.
- Shukla, A. P., et al. (2015). Food order has a significant impact on postprandial glucose and insulin levels.
  *Diabetes Care, 38*(7), e98–e99.
- Course lectures 1–9, Cognitive Technologies and Decision Support Systems (2026).
