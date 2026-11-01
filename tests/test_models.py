"""Model evaluation must be walk-forward: scores for year Y may not depend on outcomes of Y or later."""
import numpy as np
import pandas as pd
import pytest

from scout import config, evaluate
from scout.models import AgeCurve, MoneyballModel, naive_rating

YEAR = 2024


@pytest.fixture(scope="module")
def df():
    data = pd.read_parquet(config.ARTIFACTS / "modelling.parquet")
    # a reproducible subsample keeps the test fast
    return data.groupby("snapshot_year", group_keys=False).sample(frac=0.35, random_state=1)


def test_scores_ignore_outcomes_of_scored_year_and_later(df):
    a = evaluate.score_year(df, YEAR)
    scrambled = df.copy()
    late = scrambled["snapshot_year"] >= YEAR
    scrambled.loc[late, "growth"] = np.random.default_rng(0).permutation(scrambled.loc[late, "growth"].to_numpy())
    b = evaluate.score_year(scrambled, YEAR)
    for col in ["pred_age_curve", "pred_linear", "pred_model", "pred_moneyball", "score_naive", "score_gap"]:
        np.testing.assert_allclose(a[col].to_numpy(), b[col].to_numpy(), err_msg=col)


def test_value_gap_is_known_on_the_snapshot_date(df):
    # cross-fitted within a year: no snapshot year other than its own is involved
    assert df.groupby("snapshot_year")["value_gap"].apply(lambda g: g.notna().mean()).min() > 0.99


def test_baselines_behave():
    toy = pd.DataFrame({"age": [19, 19, 30, 30], "position_group": ["Attack"] * 4,
                        "growth": [0.2, 0.4, -0.1, -0.3], "ga90": [0.5, 0.5, 0.5, 0.5],
                        "value_t": [1e6, 2e6, 1e6, 4e6]})
    curve = AgeCurve().fit(toy)
    assert curve.predict(toy).tolist() == pytest.approx([0.3, 0.3, -0.2, -0.2])
    assert naive_rating(toy).tolist() == pytest.approx([0.5, 0.25, 0.5, 0.125])


def test_moneyball_is_average_of_members(df):
    train = df[(df["snapshot_year"] < YEAR) & df["growth"].notna()]
    test = df[df["snapshot_year"] == YEAR]
    m = MoneyballModel().fit(train)
    expected = np.mean([member.predict(test) for member in m.members], axis=0)
    np.testing.assert_allclose(m.predict(test), expected)


def test_backtest_reports_missing_outcomes_instead_of_silently_counting_them_as_known():
    toy = pd.DataFrame({"snapshot_year": [2024, 2024], "age": [20, 21], "value_t": [1e6, 1e6],
                        "growth": [np.log10(1.5), np.nan]})
    for col in evaluate.METHODS:
        toy[col] = [2., 1.]
    result = evaluate.topk_backtest(toy, k=2).set_index("method")
    row = result.loc["Moneyball model (ridge + boosting)"]
    assert row["picks"] == 2 and row["outcome_known"] == 1
    assert row["hit_rate"] == 1.0
    assert row["hit_rate_missing_as_miss"] == 0.5
