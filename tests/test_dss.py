"""DSS maths: Lecture 7 numbers, min-max rules, exact thresholds, AHP checks, Monte Carlo."""
import numpy as np
import pytest

from ward import dss
from ward.dss import mcda
from ward.evaluation import SUPPLIER_BENEFIT as B, SUPPLIERS as X, lecture7_check

W = np.full(4, 0.25)


def test_lecture7_reproduced():
    assert lecture7_check()["match"].all()


def test_wsm_ratio_and_topsis_match_slides():
    assert mcda.wsm(X, W, B, normalise=mcda.ratio).round(4).tolist() == [0.8472, 0.8542, 0.8295, 0.9035]
    assert mcda.topsis(X, W, B).closeness.round(4).tolist() == [0.4397, 0.5834, 0.3384, 0.7100]


def test_ahp_weights_consistency_and_validation():
    m = mcda.ahp_matrix({(1, 0): 3, (1, 2): 3, (1, 3): 2, (3, 0): 2, (3, 2): 2, (0, 2): 1}, 4)
    r = mcda.ahp_weights(m)
    assert r.weights.round(4).tolist() == [0.1411, 0.4550, 0.1411, 0.2627] and r.consistent
    with pytest.raises(ValueError):
        mcda.ahp_weights(np.array([[1, 3], [3, 1]]))
    with pytest.raises(ValueError, match="every pair"):
        mcda.ahp_matrix({(0, 1): 2}, 3)


def test_minmax_handles_zero_and_constant_columns():
    x = np.array([[0.0, 5, 1], [10, 5, 0], [5, 5, 2]])
    u = mcda.minmax(x, np.array([True, True, False]))
    assert u[:, 0].tolist() == [0.0, 1.0, 0.5] and (u[:, 1] == 0.5).all() and u[:, 2].tolist() == [0.5, 1.0, 0.0]
    with pytest.raises(ValueError):
        mcda.ratio(x, np.array([True, True, False]))          # ratio is undefined with zeros → why Ward uses min-max


def test_exact_thresholds_agree_with_a_fine_sweep():
    exact = mcda.leader_thresholds(X, W, B, 3, normalise=mcda.ratio)[0]
    assert (exact["from"], exact["to"]) == (3, 0) and exact["t"] == pytest.approx(0.4016, abs=1e-4)


def test_a_tie_at_full_weight_is_not_a_leader_change():
    """Options that all need 0 minutes meet at weight 1 on "time": that tie must not be reported as a change."""
    x = np.array([[30.0, 0.0], [10.0, 0.0], [0.0, 20.0]])        # benefit (mg/dL), extra time (min)
    benefit = np.array([True, False])
    assert mcda.leader_thresholds(x, np.array([0.5, 0.5]), benefit, 1) == []
    grid = np.linspace(0, 1, 2001)
    a, b = mcda.wsm_lines(x, np.array([0.5, 0.5]), benefit, 1)
    assert all(np.argmax(a + b * t) == 0 for t in grid[:-1])      # option 0 leads everywhere before the tie


def test_weights_validation_and_normalisation():
    assert mcda.normalize_weights([2, 2, 4]).tolist() == [0.25, 0.25, 0.5]
    for bad in ([0, 0, 0], [-1, 1, 1], [np.nan, 1, 1]):
        with pytest.raises(ValueError):
            mcda.normalize_weights(bad)


def test_contributions_sum_to_the_score():
    c = mcda.contributions(X, W, B)
    assert np.allclose(c.sum(axis=1), mcda.wsm(X, W, B))


def test_ranking_explanation_and_monte_carlo(demo):
    _, cycles, _ = demo
    problem = cycles["E3"].decision.problem
    r1 = dss.evaluate(problem, cycles["E3"].decision.policy_weights)
    r2 = dss.evaluate(problem, cycles["E3"].decision.policy_weights)
    assert r1.recommended == "swap_alternative" and r1.p_best == r2.p_best          # seeded → reproducible
    assert sum(r1.p_best.values()) == pytest.approx(1.0, abs=1e-6)
    assert len(r1.runners_up) == 2 and set(r1.explanation["deltas"]["versus"]) == {
        r1.table.loc[a, "label"] for a in r1.runners_up}
    assert "recommended" in r1.explanation["sentence"]


def test_what_if_weights_change_the_ranking(demo):
    _, cycles, _ = demo
    problem = cycles["E3"].decision.problem
    effort_first = {k: (0.9 if k == "effort" else 0.02) for k in dss.KEYS}
    assert dss.evaluate(problem, effort_first, monte_carlo=False).recommended == "keep_routine"


def test_constraints_lift_and_time_limit(demo):
    system, cycles, _ = demo
    lifted, problem = system.rank_with(cycles["E3"], allow_blocked=("post_meal_walk",))
    assert problem.alternatives.loc["post_meal_walk", "feasible"] and "post_meal_walk" in lifted.table.index
    limited, problem = system.rank_with(cycles["E3"], allow_blocked=("post_meal_walk",), max_time=10)
    assert not problem.alternatives.loc["post_meal_walk", "feasible"]
