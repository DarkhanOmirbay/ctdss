"""Risk scores for season S may only learn from seasons whose outcomes were complete (<= S - 2)."""
import numpy as np
import pandas as pd
import pytest

from scout import config, risk

SEASON = 2023


@pytest.fixture(scope="module")
def transfers():
    t = pd.read_parquet(config.ARTIFACTS / "transfers.parquet")
    return t[t["position_group"].notna()]


def test_scores_ignore_labels_that_were_not_yet_known(transfers):
    a = risk.score_season(transfers, SEASON)
    scrambled = transfers.copy()
    unknown = scrambled["season"] >= SEASON - 1
    scrambled.loc[unknown, "failure"] = np.random.default_rng(0).permutation(scrambled.loc[unknown, "failure"].to_numpy())
    b = risk.score_season(scrambled, SEASON)
    for col in ["p_baseline", "p_logistic", "p_boosting", "p_risk"]:
        np.testing.assert_allclose(a[col].to_numpy(), b[col].to_numpy(), err_msg=col)


def test_label_definition(transfers):
    expected = (transfers["minutes_after"] / transfers["to_club_minutes"] < config.FAILURE_MINUTES_SHARE).astype(int)
    assert (transfers["failure"] == expected).all()
    assert transfers["share_after"].between(0, 1.0001).all()
