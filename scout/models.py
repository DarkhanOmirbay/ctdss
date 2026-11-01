"""Market-value models.

1. Fair-value model (cross-sectional). Predicts a player's market value on date T from performance
   and context only (no value history). Fitted separately for each snapshot year with 5-fold
   cross-fitting, so every player's prediction comes from a model that never saw him. The residual
   `value_gap` = log10(actual value) − log10(fair value): negative means the player costs less than
   comparable output usually costs. Everything it uses is known on date T.

2. Growth model (forward-looking). Predicts the 12-month change in log10 market value from features
   known on date T, including the value gap and value momentum. Trained only on earlier snapshot
   years (time-based split).

   The final model averages a ridge regression and a gradient-boosting model (MoneyballModel).

3. Baselines. The age curve (median growth by age and position in the training years) and a naive
   scouting rating, goals+assists per 90 per million euros.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CATEGORICAL = ["position_group", "sub_position", "foot"]
PERFORMANCE = [
    "age", "minutes", "minutes_share", "minutes_prev", "minutes_trend", "goals90", "assists90", "ga90",
    "ga90_prev", "cards90", "on_gd90", "on_off_gd90", "club_ppg", "club_gd_pg", "league_strength",
    "europe_minutes", "height",
]
FAIR_FEATURES = PERFORMANCE + CATEGORICAL
GROWTH_FEATURES = PERFORMANCE + ["log_value", "value_trend", "value_vs_peak", "value_gap"] + CATEGORICAL

HGB_PARAMS = dict(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=40,
                  l2_regularization=0.1, categorical_features="from_dtype", random_state=0)
# Selected on the validation years 2022–2023 (walk-forward) from {base, shallow, slow_long, deep}.
GROWTH_HGB_PARAMS = {**HGB_PARAMS, "max_leaf_nodes": 15, "min_samples_leaf": 80}


def _prepare(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    X = df[cols].copy()
    for c in CATEGORICAL:
        if c in X:
            X[c] = X[c].astype("category")
    return X


def fair_value_gap(df: pd.DataFrame, folds: int = 5) -> pd.Series:
    """Cross-fitted log10(value) − log10(fair value), computed within each snapshot year."""
    gap = pd.Series(np.nan, index=df.index, name="value_gap")
    for _, year in df.groupby("snapshot_year"):
        X, y = _prepare(year, FAIR_FEATURES), year["log_value"]
        pred = pd.Series(np.nan, index=year.index)
        for train, test in KFold(folds, shuffle=True, random_state=0).split(year):
            model = HistGradientBoostingRegressor(**HGB_PARAMS).fit(X.iloc[train], y.iloc[train])
            pred.iloc[test] = model.predict(X.iloc[test])
        gap.loc[year.index] = y - pred
    return gap


@dataclass
class GrowthModel:
    """Gradient-boosted 12-month value-growth model."""
    params: dict | None = None

    def fit(self, df: pd.DataFrame) -> "GrowthModel":
        self.model = HistGradientBoostingRegressor(**(self.params or GROWTH_HGB_PARAMS))
        self.model.fit(_prepare(df, GROWTH_FEATURES), df["growth"])
        return self

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        return self.model.predict(_prepare(df, GROWTH_FEATURES))


@dataclass
class LinearGrowthModel:
    """Ridge regression on numeric features (simple ML baseline)."""

    def fit(self, df: pd.DataFrame) -> "LinearGrowthModel":
        self.cols = [c for c in GROWTH_FEATURES if c not in CATEGORICAL]
        self.medians = df[self.cols].median()
        self.model = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 3, 12)))
        self.model.fit(df[self.cols].fillna(self.medians), df["growth"])
        return self

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        return self.model.predict(df[self.cols].fillna(self.medians))


@dataclass
class MoneyballModel:
    """Final growth model: the average of the ridge and gradient-boosting predictions.

    Chosen on the validation years, where the average beat both members on MAE, rank correlation
    and the top-50 backtest.
    """

    def fit(self, df: pd.DataFrame) -> "MoneyballModel":
        self.members = [LinearGrowthModel().fit(df), GrowthModel().fit(df)]
        return self

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        return np.mean([m.predict(df) for m in self.members], axis=0)


@dataclass
class AgeCurve:
    """Median growth by (age, position) in the training years — what 'everyone knows'."""

    def fit(self, df: pd.DataFrame) -> "AgeCurve":
        key = df["age"].clip(17, 34).round().astype(int)
        self.table = df.groupby([key, df["position_group"]])["growth"].median()
        self.by_age = df.groupby(key)["growth"].median()
        return self

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        key = df["age"].clip(17, 34).round().astype(int)
        out = [self.table.get((a, p), self.by_age.get(a, 0.0)) for a, p in zip(key, df["position_group"])]
        return np.asarray(out, dtype=float)


def naive_rating(df: pd.DataFrame) -> np.ndarray:
    """A naive scout's rating: goals+assists per 90 per million euros of market value."""
    return (df["ga90"] / (df["value_t"] / 1e6)).to_numpy()
