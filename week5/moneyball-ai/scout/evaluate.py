"""Walk-forward evaluation of the value models against baselines.

For each evaluated year Y the growth models are trained on snapshots < Y only. Metrics:
- regression: MAE and R² of 12-month log10 value change, within-year Spearman rank correlation;
- scouting backtest: from the affordable pool (value <= POOL_MAX_VALUE_EUR, age <= POOL_MAX_AGE),
  pick the TOP_K players by each method's score and record what really happened to their value.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import mean_absolute_error, r2_score

from . import config, features
from .models import AgeCurve, GrowthModel, LinearGrowthModel, MoneyballModel, fair_value_gap, naive_rating


def prepare(snaps: pd.DataFrame) -> pd.DataFrame:
    """Modelling sample of every snapshot year with the cross-fitted value gap."""
    df = features.modelling_sample(snaps)
    df["value_gap"] = fair_value_gap(df)
    return df


def in_pool(df: pd.DataFrame) -> pd.Series:
    return (df["value_t"] <= config.POOL_MAX_VALUE_EUR) & (df["age"] <= config.POOL_MAX_AGE)


def score_year(df: pd.DataFrame, year: int, growth_params: dict | None = None) -> pd.DataFrame:
    """Scores of every method for snapshot `year`, models trained on earlier years only."""
    train = df[(df["snapshot_year"] < year) & df["growth"].notna()]
    test = df[df["snapshot_year"] == year].copy()
    test["pred_zero"] = 0.0
    test["pred_age_curve"] = AgeCurve().fit(train).predict(test)
    test["pred_linear"] = LinearGrowthModel().fit(train).predict(test)
    test["pred_model"] = GrowthModel(growth_params).fit(train).predict(test)
    test["pred_moneyball"] = MoneyballModel().fit(train).predict(test)
    test["score_naive"] = naive_rating(test)
    test["score_gap"] = -test["value_gap"]           # cheaper than output suggests ranks higher
    return test


METHODS = {               # column → label (ranking score used for the top-K backtest)
    "pred_moneyball": "Moneyball model (ridge + boosting)",
    "pred_model": "Growth model (gradient boosting)",
    "pred_linear": "Growth model (ridge regression)",
    "pred_age_curve": "Age curve baseline",
    "score_gap": "Fair-value gap only",
    "score_naive": "Naive rating: (G+A)/90 per €1M",
}


def regression_metrics(scored: pd.DataFrame) -> pd.DataFrame:
    s = scored[scored["growth"].notna()]
    rows = []
    for col in ["pred_zero", "pred_age_curve", "pred_linear", "pred_model", "pred_moneyball"]:
        rho = s.groupby("snapshot_year").apply(lambda d: stats.spearmanr(d[col], d["growth"]).statistic
                                              if d[col].nunique() > 1 else np.nan, include_groups=False)
        rows.append({"method": col, "MAE": mean_absolute_error(s["growth"], s[col]),
                     "R2": r2_score(s["growth"], s[col]), "spearman": rho.mean()})
    return pd.DataFrame(rows)


def topk_backtest(scored: pd.DataFrame, k: int = config.TOP_K) -> pd.DataFrame:
    """Realised 12-month value change of each method's top-k affordable picks, per year."""
    rows = []
    for year, d in scored.groupby("snapshot_year"):
        pool = d[in_pool(d)]
        def summarise(picks: pd.DataFrame, method: str) -> dict:
            g = picks["growth"]
            change = 10 ** g.dropna() - 1
            return {"year": year, "method": method, "picks": len(picks), "outcome_known": int(g.notna().sum()),
                    "mean_change": change.mean(), "median_change": change.median(),
                    "hit_rate": (change >= config.HIT_GROWTH).mean(),
                    "hit_rate_missing_as_miss": float((10 ** g - 1 >= config.HIT_GROWTH).sum() / len(g)) if len(g) else np.nan,
                    "mean_value_eur": picks["value_t"].mean()}
        rows.append(summarise(pool, "Whole pool (random pick)"))
        for col, label in METHODS.items():
            rows.append(summarise(pool.nlargest(k, col), label))
    return pd.DataFrame(rows)


def bootstrap_diff(scored: pd.DataFrame, a: str, b: str, k: int = config.TOP_K, n: int = 2000, seed: int = 0):
    """Exploratory row-bootstrap interval for the top-k mean-change difference.

    Resampling is within each observed year and repeats the ranking. This is conditional on those
    years and known outcomes; repeated players are not independent and there are only two test
    years. The interval is descriptive uncertainty, not proof of future economic returns.
    """
    rng = np.random.default_rng(seed)
    diffs = []
    years = sorted(scored["snapshot_year"].unique())
    pools = {y: scored[(scored["snapshot_year"] == y) & in_pool(scored)] for y in years}
    for _ in range(n):
        da, db_ = [], []
        for y in years:
            pool = pools[y].sample(frac=1.0, replace=True, random_state=int(rng.integers(1 << 31)))
            for col, acc in ((a, da), (b, db_)):
                g = pool.nlargest(k, col)["growth"].dropna()
                acc.append((10 ** g - 1).mean())
        diffs.append(np.mean(da) - np.mean(db_))
    diffs = np.asarray(diffs)
    return float(np.mean(diffs)), float(np.quantile(diffs, 0.025)), float(np.quantile(diffs, 0.975))


def gap_hypothesis(scored: pd.DataFrame) -> dict:
    """H1: players cheaper than their output suggests (value_gap < 0) gain more value next year.

    Tested out of sample with the age curve removed, because the gap is related to age.
    """
    s = scored[scored["growth"].notna()].copy()
    s["growth_vs_age"] = s["growth"] - s["pred_age_curve"]
    rho, p = stats.spearmanr(s["value_gap"], s["growth_vs_age"])
    s["gap_decile"] = s.groupby("snapshot_year")["value_gap"].transform(lambda x: pd.qcut(x, 10, labels=False, duplicates="drop") + 1)
    deciles = s.groupby("gap_decile").agg(n=("growth", "size"), mean_gap=("value_gap", "mean"),
                                         median_change=("growth", lambda g: float(np.median(10 ** g - 1))),
                                         median_change_vs_age=("growth_vs_age", "median"))
    low, high = s[s["gap_decile"] == 1]["growth_vs_age"], s[s["gap_decile"] == 10]["growth_vs_age"]
    u = stats.mannwhitneyu(low, high, alternative="greater")
    return {"spearman_gap_vs_growth_after_age": rho, "p_value": p,
            "mann_whitney_decile1_gt_decile10_p": u.pvalue, "deciles": deciles}
