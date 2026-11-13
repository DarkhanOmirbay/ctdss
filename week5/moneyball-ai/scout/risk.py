"""Transfer-failure risk: will a newly bought player actually play?

Sample: paid transfers (fee > 0) into a covered league, 2015-07-01 … 2025-06-30.
Label: failure = the player gets less than FAILURE_MINUTES_SHARE of the buying club's league minutes
in the 365 days after the transfer date.
Features: only what the buying club knew on the transfer date D, from the 365 days before it:
the player's minutes, output and on-pitch goal difference, the fee and fee-to-value ratio, the
step in league strength and club level, and how many established players the buying club already
has in his position. Destination league is the last covered league observed before signing;
promoted clubs with no prior covered matches have a missing league-strength feature. We do not
infer it from matches played after the transfer. The sample is conditional on observing at least
one destination league match in the outcome window, so coverage is a limitation of the label.
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from . import config

ESTABLISHED_MINUTES = 1500


def build_transfers(con: duckdb.DuckDBPyConnection, snapshots: pd.DataFrame) -> pd.DataFrame:
    con.execute("""
    create or replace temp table club_game_dates as
      select distinct game_id, club_id, date, competition_id, gf_team, ga_team from player_game_onpitch;
    create or replace temp table base as
      select row_number() over () as transfer_id, t.player_id, t.transfer_date as d, t.from_club_id, t.to_club_id,
             t.from_club_name, t.to_club_name, t.transfer_fee as fee, t.market_value_in_eur as value_at_transfer
      from transfers t
      where t.transfer_fee > 0 and t.transfer_date >= date '2015-07-01' and t.transfer_date < date '2025-07-01'
        and exists (select 1 from club_game_dates c where c.club_id = t.to_club_id
                    and c.date >= t.transfer_date and c.date < t.transfer_date + interval 365 day);
    """)
    df = con.execute(f"""
    with after as (          -- label: the player's share of the buying club's league minutes
        select b.transfer_id,
               (select count(*) from club_game_dates c where c.club_id = b.to_club_id
                  and c.date >= b.d and c.date < b.d + interval 365 day) * 90 as to_club_minutes,
               coalesce((select sum(o.minutes) from player_game_onpitch o where o.player_id = b.player_id
                  and o.club_id = b.to_club_id and o.date >= b.d and o.date < b.d + interval 365 day), 0) as minutes_after,
               (select arg_max(c.competition_id, c.date) from club_game_dates c where c.club_id = b.to_club_id
                  and c.date >= b.d - interval 365 day and c.date < b.d) as to_league
        from base b
    ),
    prior as (               -- the player's last 365 days before the transfer
        select b.transfer_id, sum(o.minutes) as minutes_prior, count(*) as games_prior,
               sum(o.goals) + sum(o.assists) as ga_prior,
               sum(o.minutes) filter (where o.complete) as minutes_c,
               sum(o.gf_on - o.ga_on) filter (where o.complete) as gd_on,
               arg_max(o.competition_id, o.date) as from_league,
               count(distinct o.club_id) as clubs_prior
        from base b join player_game_onpitch o on o.player_id = b.player_id
             and o.date >= b.d - interval 365 day and o.date < b.d
        group by 1
    ),
    prior_den as (           -- league minutes available at the clubs he played for
        select pc.transfer_id, sum(n) * 90 as club_minutes_prior from (
            select b.transfer_id, o.club_id,
                   (select count(*) from club_game_dates c where c.club_id = o.club_id
                      and c.date >= b.d - interval 365 day and c.date < b.d) as n
            from base b join (select distinct player_id, club_id, date from player_game_onpitch) o
              on o.player_id = b.player_id and o.date >= b.d - interval 365 day and o.date < b.d
            group by 1, 2, 3) pc group by 1
    ),
    club_level as (
        select b.transfer_id,
               (select avg(case when gf_team > ga_team then 3 when gf_team = ga_team then 1 else 0 end)
                  from club_game_dates c where c.club_id = b.from_club_id
                  and c.date >= b.d - interval 365 day and c.date < b.d) as from_club_ppg,
               (select avg(case when gf_team > ga_team then 3 when gf_team = ga_team then 1 else 0 end)
                  from club_game_dates c where c.club_id = b.to_club_id
                  and c.date >= b.d - interval 365 day and c.date < b.d) as to_club_ppg
        from base b
    ),
    rivals as (              -- established players already in his position at the buying club
        select b.transfer_id, count(*) as rivals_in_position from base b
        join players me on me.player_id = b.player_id
        join (select club_id, player_id, sum(o.minutes) m, min(o.date) first, max(o.date) last
              from player_game_onpitch o group by 1, 2) x on x.club_id = b.to_club_id and x.player_id <> b.player_id
        join players p on p.player_id = x.player_id and p.position = me.position
        where (select sum(o2.minutes) from player_game_onpitch o2 where o2.player_id = x.player_id
                 and o2.club_id = b.to_club_id and o2.date >= b.d - interval 365 day and o2.date < b.d) >= {ESTABLISHED_MINUTES}
        group by 1
    ),
    moves as (
        select b.transfer_id, count(t.player_id) as moves_3y from base b
        left join transfers t on t.player_id = b.player_id and t.transfer_date < b.d
             and t.transfer_date >= b.d - interval 1095 day
        group by 1
    ),
    val as (
        select b.transfer_id, arg_max(v.value_eur, v.date) as value_before
        from base b join valuations v on v.player_id = b.player_id and v.date <= b.d and v.date > b.d - interval 365 day
        group by 1
    )
    select b.*, a.to_club_minutes, a.minutes_after, a.to_league,
           p.minutes_prior, p.games_prior, p.ga_prior, p.minutes_c, p.gd_on, p.from_league, p.clubs_prior,
           pd.club_minutes_prior, cl.from_club_ppg, cl.to_club_ppg,
           coalesce(r.rivals_in_position, 0) as rivals_in_position, m.moves_3y, v.value_before,
           pl.position as position_group, pl.sub_position, pl.foot, pl.height_in_cm as height,
           date_diff('day', pl.date_of_birth, b.d) / 365.25 as age, pl.name
    from base b join after a using (transfer_id)
    left join prior p using (transfer_id)
    left join prior_den pd using (transfer_id)
    left join club_level cl using (transfer_id)
    left join rivals r using (transfer_id)
    left join moves m using (transfer_id)
    left join val v using (transfer_id)
    join players pl on pl.player_id = b.player_id
    """).df()
    return _derive(df, snapshots)


def _league_strength_table(snapshots: pd.DataFrame) -> pd.Series:
    return snapshots.dropna(subset=["league_strength"]).groupby(["league_id", "snapshot_year"])["league_strength"].first()


def _derive(df: pd.DataFrame, snapshots: pd.DataFrame) -> pd.DataFrame:
    num = [c for c in df.select_dtypes("number").columns if c not in ("transfer_id", "player_id", "from_club_id", "to_club_id")]
    df[num] = df[num].astype("float64")
    df["d"] = pd.to_datetime(df["d"])
    df["season"] = np.where(df["d"].dt.month >= 7, df["d"].dt.year, df["d"].dt.year - 1)  # snapshot year in force
    strength = _league_strength_table(snapshots)
    look = lambda lg, yr: strength.get((lg, yr), np.nan)
    df["from_strength"] = [look(lg, yr) for lg, yr in zip(df["from_league"], df["season"])]
    df["to_strength"] = [look(lg, yr) for lg, yr in zip(df["to_league"], df["season"])]
    df["league_step"] = df["to_strength"] - df["from_strength"]
    df["club_step"] = df["to_club_ppg"] - df["from_club_ppg"]
    df["minutes_share_prior"] = df["minutes_prior"] / df["club_minutes_prior"]
    df["ga90_prior"] = np.where(df["minutes_prior"] > 0, df["ga_prior"] / df["minutes_prior"] * 90, np.nan)
    df["on_gd90_prior"] = np.where(df["minutes_c"] > 0, df["gd_on"] / df["minutes_c"] * 90, np.nan)
    # Prefer the dated valuation record; the transfer-table estimate has no separate as-of date.
    df["value"] = df["value_before"]
    df["log_fee"] = np.log10(df["fee"])
    df["fee_to_value"] = np.log10(df["fee"] / df["value"].where(df["value"] > 0))
    df["from_uncovered"] = df["minutes_prior"].isna().astype(float)
    df["winter"] = df["d"].dt.month.isin([12, 1, 2]).astype(float)
    df["share_after"] = df["minutes_after"] / df["to_club_minutes"]
    df["failure"] = (df["share_after"] < config.FAILURE_MINUTES_SHARE).astype(int)
    df["position_group"] = df["position_group"].replace({"Missing": None})
    return df


NUMERIC = ["age", "height", "log_fee", "fee_to_value", "minutes_prior", "minutes_share_prior", "ga90_prior",
           "on_gd90_prior", "from_strength", "to_strength", "league_step", "from_club_ppg", "to_club_ppg",
           "club_step", "rivals_in_position", "moves_3y", "clubs_prior", "from_uncovered", "winter"]
CATS = ["position_group", "foot"]


def logistic_model() -> object:
    pre = ColumnTransformer([
        ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), NUMERIC),
        ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore")), CATS),
    ])
    return make_pipeline(pre, LogisticRegression(C=1.0, max_iter=2000))


def boosting_model() -> object:
    pre = ColumnTransformer([("num", "passthrough", NUMERIC),
                             ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATS)])
    return make_pipeline(pre, HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15,
                                                             min_samples_leaf=60, l2_regularization=0.1, random_state=0))


def baseline_model() -> object:
    """'He did not play before, he will not play now': prior minutes share alone."""
    pre = ColumnTransformer([("num", SimpleImputer(strategy="median", add_indicator=True), ["minutes_share_prior"])])
    return make_pipeline(pre, LogisticRegression(max_iter=1000))


def metrics(y: np.ndarray, p: np.ndarray) -> dict:
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return {"auc": roc_auc_score(y, p), "brier": brier_score_loss(y, p), "log_loss": log_loss(y, p),
            "base_rate": float(np.mean(y)), "n": int(len(y))}


class RiskModel:
    """Final model: the average of the logistic and boosting probabilities (chosen on season 2022)."""

    def fit(self, df: pd.DataFrame) -> "RiskModel":
        self.members = [logistic_model().fit(df, df["failure"]), boosting_model().fit(df, df["failure"])]
        return self

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        return np.mean([m.predict_proba(df)[:, 1] for m in self.members], axis=0)


# A transfer's outcome is known 365 days after it, so a model scoring season S may only learn from
# seasons <= S - 2 (every outcome complete before season S starts).
VALID_SEASONS = [2022]
TEST_SEASONS = [2023, 2024]


def score_season(df: pd.DataFrame, season: int) -> pd.DataFrame:
    train = df[df["season"] <= season - 2]
    test = df[df["season"] == season].copy()
    test["p_baseline"] = baseline_model().fit(train, train["failure"]).predict_proba(test)[:, 1]
    test["p_logistic"] = logistic_model().fit(train, train["failure"]).predict_proba(test)[:, 1]
    test["p_boosting"] = boosting_model().fit(train, train["failure"]).predict_proba(test)[:, 1]
    test["p_risk"] = (test["p_logistic"] + test["p_boosting"]) / 2
    return test


def evaluation(df: pd.DataFrame) -> dict:
    df = df[df["position_group"].notna()]
    out = {}
    for name, seasons in [("validation", VALID_SEASONS), ("test", TEST_SEASONS)]:
        scored = pd.concat([score_season(df, s) for s in seasons])
        out[name] = {"seasons": seasons,
                     "metrics": {c: metrics(scored["failure"].to_numpy(), scored[c].to_numpy())
                                 for c in ["p_baseline", "p_logistic", "p_boosting", "p_risk"]}}
        if name == "test":
            scored["bin"] = pd.qcut(scored["p_risk"], 5, labels=False)
            out[name]["calibration_quintiles"] = scored.groupby("bin").agg(
                predicted=("p_risk", "mean"), observed=("failure", "mean"), n=("failure", "size")).round(4).reset_index().to_dict(orient="records")
            cut = scored["p_risk"].quantile(0.8)
            kept = scored[scored["p_risk"] < cut]
            out[name]["avoid_riskiest_20pct"] = {"failure_rate_all": float(scored["failure"].mean()),
                                                 "failure_rate_kept": float(kept["failure"].mean()),
                                                 "failure_rate_avoided": float(scored[scored["p_risk"] >= cut]["failure"].mean())}
            out[name]["scored"] = scored
    return out
