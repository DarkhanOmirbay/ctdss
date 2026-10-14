"""The Assignment 3 → Assignment 4 link: Ward's decision, memory and perceived meal set the ranking context."""
import pytest

from ward.knowledge import KnowledgeBase
from ward.mcdm import evaluate_eligibility, run_analysis, scenario_from_ward


@pytest.fixture(scope="module")
def kb():
    return KnowledgeBase()


def test_e3_after_the_walk_was_dismissed(validated, kb):
    # E3: coaching, burrito + white rice, barrier stored after E1
    s = scenario_from_ward("coaching", ["burrito", "white_rice"], [], {"barrier:walking": "after lunch at work"}, kb)
    assert s["status"] == "routine_eligible"
    assert s["walking_feasible"] is False and s["starch_present"] and s["alternative_available"]
    assert s["sugary_drink_present"] is False
    b = run_analysis(validated, s)
    assert b["status"] == "ranked"
    assert sorted(b["eligibility"].eligible_ids) == ["A2", "A3", "A4"]   # no walk, no drink swap
    excluded = b["eligibility"].excluded.set_index("alternative_id")["reason"]
    assert "Walking" in excluded["A1"] and "sugary drink" in excluded["A5"]


def test_negated_foods_and_drinks(kb):
    s = scenario_from_ward("coaching", ["salad", "chicken", "soda"], ["white_rice", "flour_tortilla"], {}, kb)
    assert s["sugary_drink_present"] and s["walking_feasible"] and not s["starch_present"]


@pytest.mark.parametrize("decision,status", [
    ("safety_alert_and_professional_review", "safety_alert"),
    ("request_fingerstick_check", "confirmation_required"),
    ("request_more_data", "insufficient_data"),
    ("no_action", "no_action"),
    ("something_new", "insufficient_data"),
])
def test_non_coaching_decisions_block_the_ranking(validated, kb, decision, status):
    s = scenario_from_ward(decision, [], [], {}, kb)
    assert s["status"] == status
    assert run_analysis(validated, s)["status"] == "blocked"


def test_scenario_is_accepted_by_the_eligibility_contract(validated, kb):
    s = scenario_from_ward("coaching", ["burrito"], [], {}, kb)
    elig = evaluate_eligibility(validated.actions, validated.matrix, s)
    assert elig.status == "routine_eligible" and len(s["evidence"]) == 5
