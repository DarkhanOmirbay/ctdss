"""Constraint and priority changes must have explicit, predictable effects on a shortlist."""
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scout import live


@pytest.fixture
def demo(monkeypatch):
    pool = pd.DataFrame({
        "player_id": [1, 2, 3, 4], "club_id": [11, 12, 13, 14], "name": ["A", "B", "C", "Too expensive"],
        "line": ["Central midfield"] * 4, "age": [23, 24, 22, 20], "fee_m": [3., 5., 4., 200.],
        "output": [65., 90., 55., 100.], "league_strength": [6., 6.2, 5.8, 9.],
        "minutes_share": [0.8, 0.7, 0.6, 0.95], "pred_growth_pct": [20., 10., -10., 100.],
        "synthetic_risk": [0.2, 0.3, 0.4, 0.01],
    })
    monkeypatch.setattr(live, "club_context", lambda *_: {})
    monkeypatch.setattr(live, "risk_for_club", lambda model, candidates, ctx: candidates.synthetic_risk.to_numpy())
    return SimpleNamespace(pool=pool)


def test_constraints_applied_before_normalisation(demo):
    with_unaffordable = live.shortlist(demo, 99, "Central midfield", 10)
    demo.pool = demo.pool[demo.pool.player_id != 4]
    without_unaffordable = live.shortlist(demo, 99, "Central midfield", 10)
    pd.testing.assert_frame_equal(with_unaffordable.table, without_unaffordable.table)
    assert 3 not in with_unaffordable.table.player_id.tolist()  # dominated by A
    assert with_unaffordable.filtered_out["budget"] == 3
    assert with_unaffordable.filtered_out["not_dominated"] == 2


def test_infeasible_filters_return_empty_result_with_weights(demo):
    result = live.shortlist(demo, 99, "Central midfield", 0)
    assert result.table.empty and result.filtered_out["not_dominated"] == 0
    assert result.weights.weights.sum() == pytest.approx(1)
    assert result.sensitivity == {}


def test_explicit_zero_weights_are_respected(demo):
    output_only = [1, 0, 0, 0, 0, 0]
    fee_only = [0, 0, 0, 0, 1, 0]
    assert live.shortlist(demo, 99, "Central midfield", 10, weights=output_only).table.iloc[0]["name"] == "B"
    result = live.shortlist(demo, 99, "Central midfield", 10, weights=fee_only)
    assert result.table.iloc[0]["name"] == "A"
    assert result.weight_method == "direct"


@pytest.mark.parametrize("kwargs", [{"budget_m": -1}, {"max_age": np.nan}, {"min_share": 2},
                                    {"line": "Striker?"}, {"top": 0}, {"weights": [1, 1, 1, 1, 1, 1]}])
def test_bad_shortlist_inputs_are_rejected(demo, kwargs):
    args = {"club_id": 99, "line": "Central midfield", "budget_m": 10, **kwargs}
    with pytest.raises(ValueError):
        live.shortlist(demo, **args)


def test_inconsistent_ahp_cannot_silently_drive_shortlist(demo):
    judgments = dict(live.DEFAULT_JUDGMENTS)
    judgments.update({(0, 1): 9, (1, 2): 9, (0, 2): 1 / 9})
    with pytest.raises(ValueError, match="inconsistent"):
        live.shortlist(demo, 99, "Central midfield", 10, judgments=judgments)


def test_risk_input_uses_observed_multiple_clubs():
    class CaptureRisk:
        def predict_proba(self, df):
            self.features = df
            return np.full(len(df), 0.4)

    rk = CaptureRisk()
    candidates = pd.DataFrame({
        "age": [22.], "height": [180.], "value_t": [2e6], "minutes": [2000.], "minutes_share": [0.4],
        "ga90": [0.2], "on_gd90": [0.5], "league_strength": [6.0], "club_ppg": [1.5],
        "position_group": ["Midfield"], "moves_3y": [2], "clubs_prior": [2], "foot": ["right"],
    })
    live.risk_for_club(SimpleNamespace(risk=rk), candidates,
                       {"league_strength": 6.5, "club_ppg": 1.8, "established": {"Midfield": 4}})
    assert rk.features.iloc[0].clubs_prior == 2
    assert rk.features.iloc[0].rivals_in_position == 4
    assert rk.features.iloc[0].league_step == pytest.approx(0.5)
