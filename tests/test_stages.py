"""The seven cognitive functions: separate modules, chained inputs/outputs, visible effects."""
import pandas as pd
import pytest

from ward import STAGES, config, raw_from_scenario
from ward import perception as P
from ward.reasoning import KnowledgeBase


# ---------------------------------------------------------------- one pipeline, chained contracts (E1)
def test_stage_order_matches_the_assignment():
    assert STAGES == ["Perception", "Attention", "Memory", "Reasoning", "Decision-making", "Action", "Learning"]


def test_output_of_each_stage_is_input_of_the_next(demo):
    _, cycles, _ = demo
    c = cycles["E1"]
    assert c.attention.perception is c.perception
    assert c.memory.attention is c.attention
    assert c.reasoning.memory is c.memory
    assert c.decision.reasoning is c.reasoning
    assert c.action.decision is c.decision
    assert c.learning.action is c.action
    assert set(c.summary()) == set(STAGES) and all(c.summary().values())


# ---------------------------------------------------------------- T1 Perception
def test_sensor_calibration_improves_agreement(demo):
    system, _, _ = demo
    sig = P.clean_glucose(system.replay.df)
    assert P._agree(sig["dexcom"], sig["libre"]).mean() < 0.4
    assert sig["agree"].mean() > 0.9


def test_meal_log_validation_and_nlp(demo):
    system, _, _ = demo
    assert not P.meal_record(system.replay.meal_at("2022-03-31 16:36"))["plausible"]   # 761 g carbohydrate
    parsed = P.parse_text("Salad bowl with grilled chicken. No rice, no tortilla.")
    assert {"white_rice", "flour_tortilla"} <= set(parsed["negated_foods"])
    assert P.parse_text("Woke up sweaty and shaky.")["symptoms"] == ["shakiness", "sweating"]


def test_perception_extracts_meal_features(demo):
    _, cycles, _ = demo
    meal = cycles["E1"].perception.meal
    assert meal["response"]["delta"] == pytest.approx(119.0, abs=1.5)
    assert meal["post_meal_activity"]["level"] == "sedentary"
    assert {"burrito", "white_rice"} <= set(meal["foods"]["foods"])


# ---------------------------------------------------------------- T2 Attention → used by Reasoning
def test_attention_selection_drives_reasoning(demo):
    _, cycles, _ = demo
    e1, e2 = cycles["E1"], cycles["E2"]
    assert e1.attention.focus["category"] == "post-meal response"
    assert e1.reasoning.facts["meal_selected"] and e1.reasoning.state == "post_meal_spike"
    assert not e2.reasoning.facts["meal_selected"] and e2.reasoning.state == "stable_response"


def test_higher_attention_threshold_changes_the_conclusion(demo):
    system, cycles, _ = demo
    from ward import Params
    strict = system.counterfactual(cycles["E3"].raw, params=Params(select_threshold=0.95))
    assert not strict.reasoning.facts["meal_selected"]
    assert strict.reasoning.state == "stable_response"


# ---------------------------------------------------------------- T3 Memory influences later results
def test_memory_is_written_and_retrieved(demo):
    _, cycles, _ = demo
    e3 = cycles["E3"]
    assert len(e3.memory.retrieved["meal_log"]) >= 20
    assert e3.memory.retrieved["barriers"]                      # stored by the E1 feedback
    assert any("meal_events" in w for w in e3.memory.written)


def test_memory_changes_the_dss(demo):
    system, cycles, _ = demo
    e3 = cycles["E3"]
    blind = system.counterfactual(e3.raw, memory_enabled=False)
    with_mem = e3.decision.problem
    without = blind.decision.problem
    assert not with_mem.alternatives.loc["post_meal_walk", "feasible"]     # barrier from memory
    assert without.alternatives.loc["post_meal_walk", "feasible"]
    assert with_mem.matrix["evidence"].sum() > 0 == without.matrix["evidence"].sum()
    assert with_mem.alternatives.loc["swap_alternative", "detail"] != without.alternatives.loc["swap_alternative", "detail"]


def test_memory_stable_meals_match_reasoning_evidence(demo):
    """Memory retrieves exactly the stable meals that Reasoning (R10) counts as personal evidence."""
    _, cycles, _ = demo
    e3 = cycles["E3"]
    log, f = e3.memory.retrieved["meal_log"], e3.reasoning.facts
    stable = log[(log["meal_type"] == f["meal_type"]) & (log["rise"] < f["stable_delta"])]
    assert len(e3.memory.retrieved["stable_meals"]) == len(stable) > 0


def test_live_demo_flow_without_e2_gives_the_same_advice(tmp_path):
    """The live demo goes E1 → feedback → E3 without running E2. Catch-up must still read the note logged with
    the E2 meal, so E3 recommends the swap that worked before, exactly as when E2 is run by hand."""
    from ward import WardSystem, load_scenarios
    sc = {x["id"]: x for x in load_scenarios()}
    s = WardSystem(db_path=tmp_path / "live.db")
    s.reset()
    e1 = s.run(raw_from_scenario(sc["E1"]), silent=True)
    s.feedback(e1.action, **sc["E1"]["feedback"])
    e3 = s.run(raw_from_scenario(sc["E3"]), silent=True)
    alts = e3.decision.problem.alternatives
    assert e3.decision.proposal == "swap_alternative"
    assert "worked for you before" in alts.loc["swap_alternative", "detail"]
    assert not alts.loc["post_meal_walk", "feasible"]


def test_reranking_uses_the_decision_time_state(demo):
    """Learning runs after Decision-making; the DSS panel must re-rank with the state the decision used."""
    from ward import dss
    from ward.learning import load_state
    system, cycles, _ = demo
    d = cycles["E1"].decision
    again = dss.evaluate(dss.build_problem(d.reasoning, d.state), d.policy_weights, monte_carlo=False)
    assert again.recommended == d.proposal
    assert again.table["benefit_mgdl"].equals(d.system.table["benefit_mgdl"])
    assert d.state.model.version < load_state(system.ltm, system.uid).model.version   # learning moved on since


# ---------------------------------------------------------------- T4 Reasoning shows its steps
def test_reasoning_trace(demo):
    _, cycles, _ = demo
    fired = [f["rule"] for f in cycles["E1"].reasoning.fired]
    assert fired[:3] == ["R5", "R7", "R8"] and "R10" in fired
    assert [f["step"] for f in cycles["E1"].reasoning.fired] == list(range(1, len(fired) + 1))
    assert "R2" in [f["rule"] for f in cycles["E4"].reasoning.fired]


def test_knowledge_graph_queries():
    kb = KnowledgeBase()
    assert set(kb.contributors(["burrito"])) == {"flour_tortilla", "white_rice"}
    assert "post_meal_walk" in kb.actions_reducing("post_meal_spike")
    assert "salad" in kb.alternatives("flour_tortilla")


# ---------------------------------------------------------------- T5 Decision-making (the system's own choice)
EXPECTED = {"E1": ("coaching", "food_order"), "E2": ("no_action", "keep_routine"),
            "E3": ("coaching", "swap_alternative"), "E4": ("safety_alert_and_professional_review", None),
            "E5": ("request_fingerstick_check", None)}


@pytest.mark.parametrize("sid", list(EXPECTED))
def test_decisions_for_all_scenarios(demo, sid):
    _, cycles, _ = demo
    d = cycles[sid].decision
    assert (d.decision, d.proposal) == EXPECTED[sid]


@pytest.mark.parametrize("sid", ["E1", "E2", "E3"])
def test_dss_has_at_least_three_alternatives(demo, sid):
    _, cycles, _ = demo
    assert len(cycles[sid].decision.problem.feasible_ids()) >= 3


# ---------------------------------------------------------------- T6 Action reaches the outside world
def test_action_writes_files_and_records(demo):
    _, cycles, _ = demo
    e1, e4 = cycles["E1"].action, cycles["E4"].action
    for key in ("report_pdf", "outbox_json", "outbox_eml", "calendar_ics"):
        assert key in e1.files and pd.io.common.file_exists(e1.files[key])
    assert open(e1.files["calendar_ics"], encoding="utf-8").read().startswith("BEGIN:VCALENDAR")
    assert e1.recommendation_id and e1.decision_id
    assert e4.escalated and {"clinician_pdf", "clinician_eml"} <= set(e4.files)


def test_human_choice_is_executed_and_overrides_update_the_policy(demo):
    system, cycles, _ = demo
    c = system.run(raw_from_scenario({"id": "E1b", "title": "repeat", "analysis_time": "2022-04-03 13:45",
                                      "meal_time": "2022-04-03 11:45", "text": "Chicken burrito with white rice."}),
                   silent=True)
    before = dict(system.ltm.get_param(system.uid, "policy_weights", config.POLICY_WEIGHTS))
    choice = next(a for a in c.decision.system.ranking if a != c.decision.proposal)
    action, learning = system.confirm(c, choice, c.decision.policy_weights)
    assert action.chosen == choice and action.decided_by == "human"
    assert learning is not None and learning.policy_after != before
    system.ltm.set_param(system.uid, "policy_weights", before)          # leave the demo state as it was


# ---------------------------------------------------------------- T7 Learning changes behaviour
def test_model_is_retrained_every_cycle(demo):
    system, cycles, _ = demo
    versions = [v["n"] for v in system.model_versions()]
    assert versions == sorted(versions) and versions[-1] >= 25
    model = system.ltm.get_param(system.uid, "rise_model")
    assert model["loo_mae"] < model["baseline_mae"]
    assert model["coef"]["carbs"] >= 0 and model["coef"]["mean_mets"] <= 0     # signs from the knowledge graph


def test_feedback_updates_acceptance(demo):
    _, _, feedback = demo
    assert feedback["E1"].beta_after["food_order|lunch"] == [1.0, 2.0]
    assert feedback["E3"].beta_after["swap_alternative|lunch"] == [2.0, 1.0]


def test_learning_changed_the_recommendation(demo):
    system, cycles, _ = demo
    e1_version = next(v["version"] for v in system.model_versions()
                      if v["n"] == len(cycles["E1"].memory.retrieved["meal_log"]))
    then, _ = system.rank_with(cycles["E3"], model_version=e1_version)
    assert cycles["E3"].decision.proposal == "swap_alternative" != then.recommended
