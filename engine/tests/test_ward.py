"""Reproducibility checks. Run from the project root:  python -m pytest -q
The optional photo/voice models are switched off, so the tests are fast and deterministic.
"""
import pytest

from ward import GlucoseReplay, LongTermMemory, WardPipeline, load_cgmacros, load_persona, load_scenarios
from ward import knowledge as K
from ward import perception as P


@pytest.fixture(scope="module")
def replay():
    return GlucoseReplay(load_cgmacros())


@pytest.fixture(scope="module")
def run(replay, tmp_path_factory):
    db = tmp_path_factory.mktemp("memory") / "ward.db"
    ltm = LongTermMemory(db)
    ward = WardPipeline(replay, load_persona(), ltm, use_models=False)
    results = {}
    for sc in load_scenarios():
        results[sc["id"]] = ward.run(sc)
        if sc.get("feedback"):
            ward.feedback(results[sc["id"]], **sc["feedback"])
    yield results, db
    ltm.close()


def test_sensor_calibration_improves_agreement(replay):
    sig = P.clean_glucose(replay.df)
    assert P._agree(sig["dexcom"], sig["libre"]).mean() < 0.4   # raw sensors mostly disagree
    assert sig["agree"].mean() > 0.9                             # after offset correction they agree


def test_meal_log_validation_flags_implausible_record(replay):
    assert not P.meal_record(replay.meal_at("2022-03-31 16:36"))["plausible"]   # 761 g carbohydrate
    assert P.meal_record(replay.meal_at("2022-04-03 11:45"))["plausible"]


def test_nlp_negation_and_symptoms():
    parsed = P.parse_text("Salad bowl with grilled chicken. No rice, no tortilla.")
    assert {"white_rice", "flour_tortilla"} <= set(parsed["negated_foods"])
    assert {"salad", "chicken"} <= set(parsed["foods"])
    assert P.parse_text("Woke up sweaty and shaky.")["symptoms"] == ["shakiness", "sweating"]


def test_attention_high_vs_low(run):
    results, _ = run
    assert results["E1"].attention.meal_score["score"] > 0.4 > results["E2"].attention.meal_score["score"]


def test_decisions_for_all_scenarios(run):
    results, _ = run
    assert results["E1"].output["action"] == "post_meal_walk"
    assert results["E2"].output["decision"] == "no_action"
    assert results["E3"].output["action"] == "swap_alternative"          # memory changed the advice
    assert results["E4"].output["decision"] == "safety_alert_and_professional_review"
    assert results["E5"].output["decision"] == "request_fingerstick_check"


def test_long_term_memory_persists_across_runs(run):
    _, db = run
    again = LongTermMemory(db)   # a new connection simulates restarting the program
    assert again.preferences("P036") == {"barrier:walking": "after lunch at work"}
    assert again.action_feedback("P036")["post_meal_walk"]["dismissed"] == 1
    assert again.counts()["recommendations"] == 5
    again.close()


def test_knowledge_graph_queries():
    kb = K.KnowledgeBase()
    assert set(kb.contributors(["burrito"])) == {"flour_tortilla", "white_rice"}
    assert "post_meal_walk" in kb.actions_reducing("post_meal_spike")
    assert "salad" in kb.alternatives("flour_tortilla")
    assert kb.states_indicated_by(["shakiness"]) == {"hypoglycemia": ["shakiness"]}
