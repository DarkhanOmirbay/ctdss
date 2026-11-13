---
title: "Ward 2.0 — defense pack"
---

# Ward 2.0 — defense pack

For: Darkhan Omirbay, Yerzen Arman, Beknur Yerzhanov.

Inside:
- the 5-minute talk script;
- the 2-minute live demo, click by click;
- the Q&A bank;
- checklists;
- a self-assessment against the scoring sheet.

Files:
- **`Ward2_Final_Presentation.pdf`**: the slides to submit and present.
- `Ward2_Final_Presentation.pptx`: the same deck, editable, with speaker notes.
- **`Ward2_Final_Omirbay_Arman_Yerzhanov.zip`**: the code to submit.
- `ward-final/`: the git repository.

## 1. Format (from the exam document)

| Part | Time | Hard rule |
|---|---|---|
| Talk from the PDF (10 slides) | **5:00** | Stopped at 5:00; anything not shown is not graded |
| Live Streamlit demo on our laptop | **2:00** | Must show input → cycle → DSS → recommendation |
| Questions on system, code, methods | **3:00** | Feeds criterion Q (4 points) |

**Every member must be able to explain every module.** A member who cannot explain their own module costs that
function's points and lowers Q.

## 2. Roles (proposal — confirm as a team)

| Member | Talk | Demo | First to answer about |
|---|---|---|---|
| Darkhan | slides 1–3 (≈1:15) | drives the laptop | Perception, Attention, the pipeline, the UI, reproducibility |
| Yerzen | slides 4–6 (≈1:35) | — | Memory, Learning, evaluation |
| Beknur | slides 7–10 (≈1:45) | — | Reasoning, Decision-making, Action, DSS |

## 3. Talk script (5:00, ≈ 4:35 planned)

The same text is in the speaker notes of the .pptx. Speak; don't read. Point at the visual named in *Point at*.

| # | Slide | When | Speaker | Point at |
|---|---|---|---|---|
| 1 | Title | 0:00–0:10 | Darkhan | app screenshot |
| 2 | Problem, user and decision | 0:10–0:40 | Darkhan | the +119 mg/dL spike, then the three cards |
| 3 | Architecture | 0:40–1:15 | Darkhan | follow the arrows 1 → 7, then the DSS box, then "next cycle" |
| 4 | Perception + Attention | 1:15–1:45 | Yerzen | inputs → features; the ignored sensor artefact |
| 5 | Memory + Learning | 1:45–2:20 | Yerzen | walk blocked vs allowed; model line falling below the mean |
| 6 | Reasoning, Decision-making, Action | 2:20–2:50 | Yerzen | burrito → spike; safety gate → WSM → proposal; four outputs |
| 7 | DSS | 2:50–3:25 | Beknur | sliders, then recommendation, then steps 1–5 and "You confirm" |
| 8 | Results | 3:25–3:55 | Beknur | the four numbers, then the two pills |
| 9 | Limitations, risks, ethics | 3:55–4:20 | Beknur | the six cards |
| 10 | Conclusion → demo | 4:20–4:35 | Beknur | "Live demo: E1 → E3", then switch to the browser |

**Script**

1. We are Darkhan, Yerzen and Beknur. Ward 2.0 is a cognitive coach for people with type 2 diabetes. It runs the
   full cognitive cycle on real glucose data, and its decision-support module leaves the final choice to the
   person.
2. Our user is an adult with type 2 diabetes who wears a glucose sensor. This is real CGMacros data: after this
   lunch, glucose rose by 119 mg/dL and stayed above 180 for 80 minutes. Such spikes are common and modifiable,
   but generic advice is ignored because it does not fit the person. Ward supports one decision: what to change
   after this kind of meal — walk, swap the starch, change the food order, eat less starch, or nothing.
3. One pipeline, seven separate modules: each stage's output is the next stage's input.
   - Perception turns sensor data, the meal note, a photo and a voice note into features.
   - Attention selects what matters.
   - Memory brings back history and barriers.
   - Reasoning infers the options and constraints.
   - Decision-making makes Ward's own proposal. The DSS shows the ranking and why — and you decide.
   - Action delivers the result, and Learning updates the model and weights for the next cycle.
4. Perception fuses two real glucose sensors, fills short gaps and extracts features such as the peak and the
   rise. Text uses rule-based NLP; photos and voice use an optional ViT and Whisper. Attention scores every item
   with named weights plus an IsolationForest novelty signal. Here, at night: a confirmed low and the symptoms pass
   the threshold; a false low from one sensor scores 0.1 and is ignored.
5. Memory is SQLite long-term memory plus working memory, and it changes results. For the same lunch, with memory
   the walk is blocked — the person said they can't walk after lunch at work — and Ward has personal evidence;
   without memory, neither. Learning has three parts:
   - a personal ridge model of the glucose rise, retrained every meal;
   - Beta acceptance from feedback;
   - policy weights that move when the person overrides Ward.

   The model's error falls to 29 mg/dL, while predicting the mean stays near 58.
6. Reasoning forward-chains twelve IF–THEN rules over a knowledge graph — burrito, white rice, fast carbohydrate,
   spike — and shows every step. Decision-making applies the safety gate first, so lows go to a professional. Then
   it ranks the options by WSM with Ward's policy weights: that is Ward's own choice. Action makes the result leave
   the app: a message, a PDF report, an e-mail, a calendar reminder and database records.
7. The DSS. Reasoning gives four to six alternatives, each scored on six criteria:
   - three benefits: expected reduction from the personal model, acceptance from feedback, personal evidence from
     memory;
   - three costs: time, effort and risk.

   You set the weights with sliders or AHP. WSM ranks, TOPSIS cross-checks, and the explanation shows each
   criterion's contribution. What-if, sensitivity and Monte Carlo test robustness. Then you confirm any option,
   and Action executes it.
8. Results: all five scenarios reach the expected decision. Predicting each meal only from earlier ones, the
   personal model's error is 29 mg/dL against 58 for the mean. Our WSM, TOPSIS and AHP reproduce Lecture 7
   exactly. WSM and TOPSIS agree on the winner for 83 to 90 percent of random weights. Learning matters: the same
   lunch with the first model gives "keep routine"; with the learned model, the swap.
9. Limits:
   - one participant and about thirty meals, so the model is associational, not causal;
   - the data is replayed and our feedback scripted;
   - effort ratings are our judgement.

   Ward is not a medical device: safety rules come first and lows escalate to a professional. Data stays local,
   media need consent, and memory can be deleted. The person decides and stays responsible.
10. Ward closes the cognitive loop: seven separate modules in one pipeline, a DSS that ranks and explains while
    the person decides, and learning from feedback. Now the live demo: scenario E1, then E3 after feedback.

## 4. Live demo (2:00)

**Prepared before the clock starts:**
- the app is running and the browser is open at http://localhost:8501;
- **Load demo** has been pressed, so E1 is selected and memory is empty;
- the sidebar is open;
- browser zoom is about 90 %, so the stepper and tabs fit the projector.

| Time | Do | Say (short) |
|---|---|---|
| 0:00 | Point at the sidebar: scenario E1, meal note, photo ✓ | "Input: real CGM data, this meal note and photo." |
| 0:05 | **▶ Run cognitive cycle** (≈ 4 s) | "One cycle through all seven modules." |
| 0:12 | Point along the 7 step cards | "Each card is one module's output: rise +119, lunch selected, 14 meals recalled, rules fired, food order proposed, files written, model retrained." |
| 0:25 | Click tabs **1 → 4** (≈ 4 s each) | Perception chart · Attention ranking · Memory with/without · Reasoning trace and graph |
| 0:42 | Tab **5 · Decision-making** | "Ward's own choice: food order, WSM 0.64. Below is the DSS." |
| 0:50 | Drag **Effort** from 15 to about 50 | "If effort matters more to me, *keep routine* wins — ranking, chart and explanation update immediately. Sensitivity shows the switch at 31 %." |
| 1:02 | Click preset **Policy** | "Back to Ward's weights." |
| 1:05 | Keep *food order* selected → **✅ Confirm my decision** | "I decide; Action executes my choice." **Key path complete (≈ 1:10).** |
| 1:12 | Tab **7 · Learning** → **Send feedback** (prefilled: dismissed, "…can't walk after lunch, I'm at work") | "Ward stores the barrier and lowers acceptance." |
| 1:20 | Sidebar: Scenario → **E3** → **▶ Run** (≈ 3 s) | "Four days later, a similar lunch." |
| 1:30 | Tab **5** | "The walk is now blocked by my barrier. Ward recommends beans instead of white rice — it worked for me before — about 32 mg/dL lower." |
| 1:45 | Tab **6 · Action** | "Message, PDF report, e-mail and calendar reminder are written." |
| 1:55 | Stop | — |

**If something goes wrong:**
- **Load demo**, then ▶ Run (about 5 s), and continue from 0:42.
- A frozen page: refresh the browser. Memory lives on the server.
- **Never restart the server during the demo**: a crash plus a restart scores U1 = 2.
- Use the backup laptop.

The result is deterministic. E1 → feedback → E3 gives swap 0.64 vs keep routine 0.60, with the walk blocked. This
holds even if you forget to reset the weights: a test drives exactly that path.

## 5. Q&A bank (answer in ≤ 20 s, then offer to show the code)

### System

- **Why is this a cognitive system and not just a model?** It runs perceive → attend → remember → reason →
  decide → act → learn as seven modules. Each module has a typed input and output, and stored memory and learned
  parameters change the next decision.
- **Where is one module's output the next module's input?** In `ward/pipeline.py`, `WardSystem.run`. Each result
  object holds its upstream result, and `test_output_of_each_stage_is_input_of_the_next` checks it.
- **Did you use an LLM?** No. Every function is explicit code. The optional models are a ViT for photos and
  Whisper for voice.
- **What is real and what is not?**
  - Real: the CGM, activity and meal log are participant 36 of CGMacros (PhysioNet, CC BY-NC-SA 4.0).
  - Ours: the meal notes, feedback and effort ratings.
  - Synthetic: the voice note, made with text-to-speech.

### Perception — `ward/perception.py` · `perceive`

- **How do you handle noisy sensors?**
  - Both sensors are resampled to 5 min.
  - Implausible values are removed and gaps of 15 min or less are interpolated.
  - Libre is calibrated to Dexcom with a rolling 24-hour median offset, and agreement is checked.
  - The result is a quality score with flags.
- **Which features?** Pre-meal baseline, peak, rise, minutes above 180, time to peak, iAUC, fastest rate of rise,
  and mean METs after the meal.
- **Text?** Rule-based NLP: tokens, plurals, a multi-word food lexicon and negation ("no rice"). It is
  transparent and runs offline.

### Attention — `ward/attention.py` · `attend`

- **How is importance computed?**
  - The meal score is 0.30·rise + 0.20·peak + 0.15·time above 180 + 0.10·speed + 0.15·deviation from your usual
    + 0.10·no activity.
  - Safety items have fixed top priority.
  - Items under 0.40 are ignored.
- **What does IsolationForest add?** It flags responses that are unusual for this person (200 trees, over their
  meal history).
- **What changes if you raise the threshold?** Reasoning only sees selected items. At 0.95 the E3 meal is ignored
  and the state becomes "stable" (`test_higher_attention_threshold_changes_the_conclusion`).

### Memory — `ward/memory.py` · `remember`

- **Short- vs long-term?** Working memory holds the last 3 h of readings and the session log. Long-term memory is
  SQLite, with these tables:
  - profile, meal_events, recommendations, decisions;
  - feedback, preferences (barriers);
  - learned_params, learning_log.
- **How does memory change the result?** For the same E3 input without memory, the walk is allowed, personal
  evidence is 0 instead of 3.25, the swap plan is different and there is no personal model. The Memory tab shows
  this.
- **Privacy?** Data stays local. E-mail addresses and phone numbers are removed from notes, photo paths are kept
  only with consent, and **Forget memory** deletes everything.

### Reasoning — `ward/reasoning.py` · `reason`

- **Method?** Forward chaining over 12 IF–THEN rules until nothing new follows, on a knowledge graph of 74 nodes
  and 86 edges (networkx). The rules in order:
  - R1–R4: safety and data quality;
  - R5/R6: spike or stable;
  - R7: carbohydrate attribution;
  - R8: candidate actions;
  - R9: barriers;
  - R10: evidence;
  - R11: walking risk;
  - R12: no change.
- **Why rules and not a Bayesian network?** There is too little data to estimate probability tables, and every
  conclusion here has a visible reason that can be tested.

### Decision-making — `ward/decision.py` · `decide`

- **How is this different from the DSS?** Decision-making is Ward's **own** choice: the safety gate, then WSM with
  its policy weights. The DSS is the **human's** interactive layer on the same matrix: their weights, what-if, and
  the final confirmation.
- **What is the safety gate?**
  - Confirmed hypoglycaemia → safety alert and professional review.
  - Unverified low → fingerstick check.
  - Low confidence → ask first. No coaching then.

### Action — `ward/action.py` · `act`

- **What leaves the system?**
  - a message;
  - a PDF report;
  - recommendation and decision records;
  - an outbox notification (.json and .eml);
  - a calendar reminder (.ics);
  - for safety cases, a clinician PDF and e-mail.

  The human's choice is recorded with `decided_by = user`.

### Learning — `ward/learning.py`

- **What is learned?**
  1. A ridge regression of the person's glucose rise from carbohydrate, fibre, protein, activity and breakfast,
     retrained every cycle.
  2. Beta(a, b) acceptance per action and meal type.
  3. Policy weights updated when the human overrides Ward.
- **Why sign constraints?** About 30 meals is too few. Early fits gave carbohydrate a *negative* effect, so signs
  follow the knowledge graph (positive coefficients on sign-oriented features).
- **Is the improvement real?** Each meal is predicted only from earlier meals, with no look-ahead: 29.0 vs 57.9
  mg/dL over 21 predictions. Leave-one-out on 29 meals: 28.4 vs 56.2.
- **Beta update?** Accepted → a + 1, dismissed → b + 1, and acceptance = a/(a + b). For example, food order after
  lunch went from Beta(1,1) to Beta(1,2), so 0.50 → 0.33.
- **Policy update?** w ← normalise(max(w + 0.2·(u_human − u_system), 0.02)).
- **How do you show the behaviour changed?** E3 with the model from E1 gives "keep routine"; with the learned model
  it gives "swap". The Learning tab can also re-rank with any earlier model version.

### DSS — `ward/dss/`

- **Why WSM?** It is transparent and compensatory, and each term w·u is the contribution we show.
- **Why min–max and not the lecture's ratio normalisation?** Time, risk and the keep-routine benefit are exactly 0,
  where min/x is undefined. A constant criterion gets 0.5.
- **TOPSIS?** Vector normalisation, then weighting, then distances to the ideal and anti-ideal: C = D⁻/(D⁺ + D⁻).
  It is a cross-check, and disagreement is flagged.
- **AHP?** Saaty pairwise judgements. Weights come from the row geometric mean, CR = CI/RI with RI(6) = 1.24, and
  the weights are applied only if CR ≤ 0.10.
- **Sensitivity thresholds?** With the other weights kept in proportion, each WSM score is a line a + b·t, so the
  switch points are exact line intersections. This reproduces Lecture 7's 40.16 %.
- **Monte Carlo?** 2 000 draws: expected reduction from a triangular distribution (±50 %, or the food-order
  literature range), acceptance from its Beta. The output is P(rank 1); for E3, swap 0.44 vs keep routine 0.31.
- **Where do the criterion values come from?**
  - Reduction: the personal model, the nutrient table and the knowledge graph.
  - Acceptance: Beta.
  - Evidence: Memory → R10.
  - Time and effort: the catalogue (editable).
  - Risk: R11.
- **Where is the human?** They set the weights, constraints and ratings, see the ranking and the explanation, and
  confirm any option. Action executes it, and an override updates Ward's policy.

### Evaluation and limits

- **How did you evaluate?**
  - 5/5 scenarios.
  - One-step-ahead error.
  - Lecture 7 numbers reproduced: 6/6.
  - WSM–TOPSIS agreement over 1 000 random weight vectors.
  - Monte Carlo robustness.
  - Learning and memory effects.
  - 40 automated tests, including the UI.
- **Biggest limitations?**
  - n = 1;
  - associational, not causal;
  - replayed data and scripted feedback;
  - effort ratings are our judgement;
  - an English food lexicon;
  - not clinically validated.
- **With more time?** More participants, a prospective study, a causal walking effect, attention weights learned
  from outcomes, and clinician review of the rules.
- **Will it run on my machine?** Yes, with Python 3.11 or newer except 3.14.1. Run `pip install -r
  requirements.txt` and then `streamlit run app.py`. It was tested from the zip in fresh environments on 3.11,
  3.12, 3.13 and 3.14.0.

## 6. Checklists

**Rehearsals**
- Three timed runs: talk ≤ 4:50 and demo ≤ 1:55.
- Then a mock Q&A where each member answers questions about *another* member's module.
- One member scores the run with the sheet in §7.

**Day before (demo laptop)**
- Unzip the submission zip into a new folder.
- Run `python3 -m venv .venv` → `source .venv/bin/activate` → `pip install -r requirements.txt` →
  `streamlit run app.py`.
- Click through E1 → feedback → E3 once.
- `python --version` must not be 3.14.1.
- This Mac's shell profile sets `PYTHONPATH=:/usr/local/lib/python3.14/site-packages`. Start the demo with
  `env -u PYTHONPATH .venv/bin/streamlit run app.py` so no outside packages are mixed in.
- Copy the PDF to the laptop and a USB stick, and e-mail it to yourselves. Open it full-screen once.
- The backup laptop gets the same setup.

**10 minutes before**
- Charge the laptop and turn on Do Not Disturb. Close messengers and e-mail.
- Start the app and press **Load demo**. Keep E1 selected and tab 1 visible.
- Set browser zoom to about 90 % and hide the bookmarks bar.
- Open the PDF on slide 1, full-screen.

## 7. Self-assessment against the scoring sheet

| Part | Criterion | Max | Our evidence | Watch out |
|---|---|---:|---|---|
| A | T1–T7 functions | 21 | 7 modules, typed in/out, tabs 1–7, tests per stage | everyone must explain every module |
| A | D1 alternatives & criteria | 2 | 3–6 alternatives, 6 criteria marked ↑/↓, sliders | — |
| A | D2 model | 3 | WSM + TOPSIS + AHP + Monte Carlo; Lecture 7 reproduced | know the min–max reason |
| A | D3 recommendation | 2 | card + chart + table | — |
| A | D4 explainability | 1 | contributions + runner-up chart + sentence | — |
| A | D5 what-if | 2 | sliders, AHP, ratings, constraints, sensitivity, Monte Carlo | show it live (demo 0:50) |
| A | E1 single cycle | 3 | stepper; `WardSystem.run` | — |
| A | E2 reproducibility | 2 | README, requirements, data, clean-install log | submit the zip we tested |
| A | Q defense | 4 | §5 | short answers; show the code |
| B | P1–P7 | 40 | 10 slides, ≤ 32 words, ≥ 18 pt, a visual on every slide; notes ≈ 4:35 | timing, not reading |
| C | U1–U6 | 20 | live, no errors, 7 tabs, DSS panel, demo path ≈ 1:10 | do not restart the server |

**Still open for the team**
1. Confirm the roles in §2. The split there is a proposal.
2. Optional: record a real voice note to replace the synthetic one.
   - Files: `ward-final/data/demo_inputs/voice_lunch_2022-04-07.wav`, plus its transcript `.txt`.
   - Then update the "Synthetic" line in the README.
3. Rehearse three times, and run a mock Q&A.
