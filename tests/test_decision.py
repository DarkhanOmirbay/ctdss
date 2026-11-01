"""The decision layer reproduces Lecture 7's worked supplier example (suppliers A–D)."""
import numpy as np
import pytest

from scout import decision

X = np.array([[100, 8, 5, 9], [90, 7, 4, 8], [110, 9, 6, 9], [95, 8, 3, 7]], float)  # price, quality, time, reliability
BENEFIT = np.array([False, True, False, True])
W = np.full(4, 0.25)


def test_wsm_with_lecture_normalisation():
    s = decision.wsm(X, W, BENEFIT, normalise=decision.ratio)
    assert s.round(4).tolist() == [0.8472, 0.8542, 0.8295, 0.9035]


def test_topsis_matches_slides():
    r = decision.topsis(X, W, BENEFIT)
    assert r.closeness.round(4).tolist() == [0.4397, 0.5834, 0.3384, 0.7100]
    assert r.d_plus.round(5).tolist() == [0.05752, 0.04385, 0.08472, 0.03451]
    assert r.ideal.round(5).tolist() == [0.11361, 0.14008, 0.08087, 0.13568]


def test_ahp_weights_and_consistency():
    m = decision.ahp_matrix({(1, 0): 3, (1, 2): 3, (1, 3): 2, (3, 0): 2, (3, 2): 2, (0, 2): 1}, 4)
    r = decision.ahp_weights(m)
    assert r.weights.round(4).tolist() == [0.1411, 0.4550, 0.1411, 0.2627]
    assert r.cr == pytest.approx(0.00384, abs=1e-5) and r.consistent


def test_ahp_rejects_non_reciprocal():
    with pytest.raises(ValueError):
        decision.ahp_weights(np.array([[1, 3], [3, 1]]))


def test_leader_change_threshold():
    score = lambda x, w, b: decision.wsm(x, w, b, normalise=decision.ratio)
    sweep = decision.weight_sweep(score, X, W, BENEFIT, j=3, grid=np.linspace(0, 1, 10001))
    t, old, new = decision.leader_changes(sweep)[0]
    assert (old, new) == (3, 0)                    # D → A
    assert t == pytest.approx(0.4016, abs=1e-3)    # slide 40


def test_pareto_and_minmax():
    assert decision.pareto_mask(X, BENEFIT).all()  # slide 43: no dominated supplier
    y = np.vstack([X, [120, 6, 7, 6]])             # a supplier worse than A everywhere
    assert decision.pareto_mask(y, BENEFIT).tolist() == [True, True, True, True, False]
    u = decision.minmax(X, BENEFIT)
    assert u[:, 0].tolist() == pytest.approx([0.5, 1.0, 0.0, 0.75])


@pytest.mark.parametrize("matrix", [np.array(1), np.ones(3), np.empty((0, 0)),
                                    np.array([[1, -2], [-0.5, 1]]),
                                    np.array([[1, np.nan], [1, 1]])])
def test_ahp_rejects_invalid_matrices(matrix):
    with pytest.raises(ValueError):
        decision.ahp_weights(matrix)


def test_ahp_requires_complete_nonduplicated_pairs():
    with pytest.raises(ValueError, match="every pair"):
        decision.ahp_matrix({(0, 1): 2}, 3)
    with pytest.raises(ValueError, match="only once"):
        decision.ahp_matrix({(0, 1): 2, (1, 0): 0.5}, 2)
    with pytest.raises(ValueError, match="comparison scale"):
        decision.ahp_matrix({(0, 1): 0}, 2)


@pytest.mark.parametrize("weights", [[1, 0, 0, 1], [0, 0, 0, 0], [-0.5, 0.5, 0.5, 0.5],
                                      [0.25, 0.25, np.nan, 0.25], [1]])
def test_invalid_weights_cannot_produce_ranking(weights):
    for fn in (decision.wsm, decision.topsis):
        with pytest.raises(ValueError, match="weights"):
            fn(X, weights, BENEFIT)


def test_singleton_and_identical_alternatives_are_neutral():
    for x in (X[:1], np.repeat(X[:1], 3, axis=0), np.zeros((3, 4))):
        assert decision.wsm(x, W, BENEFIT) == pytest.approx(np.full(len(x), 0.5))
        assert decision.topsis(x, W, BENEFIT).closeness == pytest.approx(np.full(len(x), 0.5))
    assert decision.pareto_mask(np.repeat(X[:1], 3, axis=0), BENEFIT).all()


def test_zero_weight_criterion_cannot_change_scores():
    w = np.array([0.5, 0.5, 0, 0])
    changed = X.copy(); changed[:, 2:] *= 100
    np.testing.assert_allclose(decision.topsis(X, w, BENEFIT).closeness,
                               decision.topsis(changed, w, BENEFIT).closeness)


def test_nonfinite_matrix_rejected():
    x = X.copy(); x[0, 0] = np.nan
    with pytest.raises(ValueError, match="finite"):
        decision.topsis(x, W, BENEFIT)
