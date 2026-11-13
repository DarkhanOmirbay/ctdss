# Grading map — where each criterion of the scoring sheet can be checked

**Student(s):** Darkhan Omirbay, Yerzen Arman, Beknur Yerzhanov
**System topic:** Ward 2.0 — a cognitive lifestyle coach for type 2 diabetes with a decision-support module
**Examiner's comment:**

UI locations refer to the running app (`streamlit run app.py`, then **Load demo** → **▶ Run cognitive cycle**).
Tests are run with `python -m pytest -q` after `pip install -r requirements-dev.txt`.

## Part A — Technical implementation (40)

| No. | Criterion | Max | Score | Where to see it in the app | Code | Tests |
|---|---|---:|---:|---|---|---|
| T1 | Perception | 3 | | Tab **1 · Perception**: raw vs cleaned CGM chart, quality score and flags, extracted features, text/photo/voice results; sidebar uploads (CSV, photo, voice) | `ward/perception.py` · `perceive` | `test_sensor_calibration_improves_agreement`, `test_meal_log_validation_and_nlp`, `test_perception_extracts_meal_features` |
| T2 | Attention | 3 | | Tab **2 · Attention**: importance ranking with threshold line, pass / needs confirmation / ignored, reasons, score parts (E4 shows a false low being ignored) | `ward/attention.py` · `attend` | `test_attention_selection_drives_reasoning`, `test_higher_attention_threshold_changes_the_conclusion` |
| T3 | Memory | 3 | | Tab **3 · Memory**: record counts, what was retrieved (barriers, feedback history, stable meals) and written; the same input with vs without long-term memory | `ward/memory.py` · `remember` | `test_memory_is_written_and_retrieved`, `test_memory_changes_the_dss`, `test_memory_stable_meals_match_reasoning_evidence`, `test_live_demo_flow_without_e2_gives_the_same_advice` |
| T4 | Reasoning | 3 | | Tab **4 · Reasoning**: ordered inference trace (rules R1–R12), what is handed to Decision-making, knowledge graph with the path behind the decision in red | `ward/reasoning.py` · `reason` | `test_reasoning_trace`, `test_knowledge_graph_queries` |
| T5 | Decision-making | 3 | | Tab **5 · Decision-making**: safety gate, then Ward's own proposal with its WSM score under the policy weights | `ward/decision.py` · `decide` | `test_decisions_for_all_scenarios[E1–E5]`, `test_reranking_uses_the_decision_time_state` |
| T6 | Action | 3 | | Tab **6 · Action**: message, record ids, download buttons for the PDF report, outbox .json/.eml, calendar .ics; clinician PDF/e-mail in E4 | `ward/action.py` · `act` | `test_action_writes_files_and_records`, `test_human_choice_is_executed_and_overrides_update_the_policy` |
| T7 | Learning | 3 | | Tab **7 · Learning**: model coefficients before → after, error curve as meals accumulate, feedback form with the acceptance update, the same meal re-ranked with an older model, policy weights | `ward/learning.py` · `learn`, `learn_from_feedback`, `learn_from_choice` | `test_model_is_retrained_every_cycle`, `test_feedback_updates_acceptance`, `test_learning_changed_the_recommendation` |
| D1 | Alternatives and criteria (DSS) | 2 | | DSS panel: 3–6 alternatives (blocked ones shown with the reason), six criteria marked ↑ benefit / ↓ cost, weight sliders and presets | `ward/dss/criteria.py` · `build_problem` | `test_dss_has_at_least_three_alternatives[E1–E3]` |
| D2 | Decision model (DSS) | 3 | | "Method & why" and "Method details & data sources" expanders: WSM with min–max normalisation, TOPSIS cross-check, AHP with consistency ratio, Monte Carlo | `ward/dss/mcda.py` | `test_lecture7_reproduced`, `test_wsm_ratio_and_topsis_match_slides`, `test_ahp_weights_consistency_and_validation`, `test_minmax_handles_zero_and_constant_columns`, `test_contributions_sum_to_the_score` |
| D3 | Recommendation and ranking (DSS) | 2 | | "Recommended for you: …" card, ranking chart and ranking table (WSM and TOPSIS) | `ward/dss/__init__.py` · `evaluate` | `test_ranking_explanation_and_monte_carlo` |
| D4 | Explainability (DSS) | 1 | | Generated sentence; contribution of each criterion (stacked bars); "Why not the runners-up?" chart | `ward/dss/explain.py` · `explain` | `test_ranking_explanation_and_monte_carlo` |
| D5 | What-if / sensitivity analysis (DSS) | 2 | | Weight sliders, AHP, time/effort ratings editor, "allow anyway" and maximum-time constraints: the ranking updates immediately. Sensitivity chart with exact leader-change thresholds; Monte Carlo P(best) | `ward/dss/mcda.py` · `wsm_lines`, `leader_thresholds`, `monte_carlo_best` | `test_what_if_weights_change_the_ranking`, `test_constraints_lift_and_time_limit`, `test_exact_thresholds_agree_with_a_fine_sweep`, `test_a_tie_at_full_weight_is_not_a_leader_change` |
| E1 | Single cognitive cycle | 3 | | Stepper at the top: one scenario through all seven stages with each stage's output and time | `ward/pipeline.py` · `WardSystem.run` | `test_stage_order_matches_the_assignment`, `test_output_of_each_stage_is_input_of_the_next` |
| E2 | Reproducibility (zip) | 2 | | README §1; `requirements.txt`; test data in `data/` | `docs/reproducibility.md` | clean-install log (fresh venv, plain pip, Python 3.11–3.14) |
| Q | Defense (Q&A, 3 min) | 4 | | — | `docs/method_choices.md` (method choices and limitations per module) | — |
| | **Total A** | **40** | | | | |

## Part B — PDF presentation (40)

| No. | Criterion | Max | Score | Slide |
|---|---|---:|---:|---|
| P1 | Problem, user and decision context | 5 | | 2 |
| P2 | Architecture and cognitive cycle | 7 | | 3 |
| P3 | Implementation of the 7 cognitive functions | 8 | | 4–6 |
| P4 | DSS element | 6 | | 7 |
| P5 | Results, limitations, ethics | 4 | | 8–9 |
| P6 | Visual style: no text-heavy slides | 6 | | all (10 slides) |
| P7 | Timing and delivery | 4 | | — |
| | Penalty for extra slides: × (−4) | — | | 10 slides, no extra |
| | **Total B** | **40** | | |

## Part C — Streamlit UI (20)

| No. | Criterion | Max | Score | Where to see it |
|---|---|---:|---:|---|
| U1 | Launch and stability | 4 | | Live run; `tests/test_app.py` drives the whole demo path headlessly without exceptions |
| U2 | Input and interaction | 3 | | Sidebar: scenario, any logged meal, own data (text, photo, voice, CGM CSV); thresholds; DSS weights, ratings and constraints, all without a restart |
| U3 | Visibility of the cognitive cycle | 4 | | Stepper (7 stages) and tabs 1–7 |
| U4 | DSS interface | 4 | | Tab 5: weight sliders · ranking table and chart · recommendation with explanation · live what-if and sensitivity |
| U5 | Clarity and UX | 3 | | One plain-language line and an input → output line per tab; "Method & why" expanders; one colour per alternative |
| U6 | Demo discipline (2 min) | 2 | | README "Demo path": input → cycle → DSS → recommendation in the first minute |
| | **Total C** | **20** | | |

**Final score (A + B + C), max 100:**
