"""Live decision support for the summer-2026 window (snapshot 1 July 2026).

Final models are trained on everything whose outcome is known by then: value growth on snapshots
2015–2025, transfer risk on seasons up to 2024. The pool is every covered-league player with
>= MIN_MINUTES league minutes in 2025/26 and a market value.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import duckdb
import numpy as np
import pandas as pd

from . import config, decision, risk
from .models import MoneyballModel

FEE_TO_VALUE = 1.0          # median paid fee was 0.93× market value in 2022–24 (IQR 0.56–1.43); 1.0 is cautious
FEE_RANGE = (0.56, 1.43)

LINES = {                   # sub-position → squad line used for needs and candidate search
    "Goalkeeper": "Goalkeeper", "Centre-Back": "Centre-back", "Left-Back": "Full-back", "Right-Back": "Full-back",
    "Defensive Midfield": "Central midfield", "Central Midfield": "Central midfield",
    "Attacking Midfield": "Attacking midfield / wing", "Left Winger": "Attacking midfield / wing",
    "Right Winger": "Attacking midfield / wing", "Left Midfield": "Attacking midfield / wing",
    "Right Midfield": "Attacking midfield / wing", "Centre-Forward": "Centre-forward", "Second Striker": "Centre-forward",
}
# output score: weight on goals+assists per 90 vs on-pitch goal difference per 90, by position group
OUTPUT_MIX = {"Attack": 0.6, "Midfield": 0.4, "Defender": 0.15, "Goalkeeper": 0.0}

CRITERIA = [               # key, label, benefit?, unit
    ("output", "On-pitch output (position percentile)", True, "pct"),
    ("league_strength", "League level (median regular value, log10 €)", True, "log10 €"),
    ("minutes_share", "Reliability (share of club minutes)", True, "share"),
    ("pred_growth_pct", "Resale upside (predicted 12-month value change)", True, "%"),
    ("fee_m", "Assumed fee (market value × 1.0)", False, "€M"),
    ("risk", "Failure risk (P < 30 % of minutes)", False, "probability"),
]
# Default sporting-director judgments on Saaty's scale (row criterion vs column criterion)
DEFAULT_JUDGMENTS = {
    (0, 1): 3, (0, 2): 2, (0, 3): 2, (0, 4): 1, (0, 5): 1,
    (1, 2): 1 / 2, (1, 3): 1 / 2, (1, 4): 1 / 3, (1, 5): 1 / 3,
    (2, 3): 1, (2, 4): 1 / 2, (2, 5): 1 / 2,
    (3, 4): 1 / 2, (3, 5): 1 / 2,
    (4, 5): 1,
}


@dataclass
class LiveModels:
    growth: MoneyballModel
    risk: risk.RiskModel
    pool: pd.DataFrame
    snapshot: pd.DataFrame
    con: duckdb.DuckDBPyConnection = field(repr=False)


def _output_scores(pool: pd.DataFrame) -> pd.Series:
    """Position-specific percentile mix of (G+A)/90 and on-pitch goal difference per 90."""
    score = pd.Series(np.nan, index=pool.index)
    for pos, d in pool.groupby("position_group"):
        a = OUTPUT_MIX.get(pos, 0.3)
        pct = lambda c: d[c].rank(pct=True).fillna(0.5)
        score.loc[d.index] = 100 * (a * pct("ga90") + (1 - a) * pct("on_gd90"))
    return score


def train(con: duckdb.DuckDBPyConnection) -> LiveModels:
    df = pd.read_parquet(config.ARTIFACTS / "modelling.parquet")
    snaps = pd.read_parquet(config.ARTIFACTS / "snapshots.parquet")
    transfers = pd.read_parquet(config.ARTIFACTS / "transfers.parquet")
    growth = MoneyballModel().fit(df[(df["snapshot_year"] < config.LIVE_YEAR) & df["growth"].notna()])
    rk = risk.RiskModel().fit(transfers[(transfers["season"] <= config.LIVE_YEAR - 2) & transfers["position_group"].notna()])
    pool = df[df["snapshot_year"] == config.LIVE_YEAR].copy()
    pool["pred_growth"] = growth.predict(pool)
    pool["pred_growth_pct"] = (10 ** pool["pred_growth"] - 1) * 100
    pool["output"] = _output_scores(pool)
    pool["line"] = pool["sub_position"].map(LINES)
    pool["fee_m"] = pool["value_t"] * FEE_TO_VALUE / 1e6
    moves = con.execute(f"""select player_id, count(*) as moves_3y from transfers
        where transfer_date < date '{config.snapshot_date(config.LIVE_YEAR)}'
          and transfer_date >= date '{config.snapshot_date(config.LIVE_YEAR)}' - interval 1095 day group by 1""").df()
    clubs_prior = con.execute(f"""select player_id, count(distinct club_id) as clubs_prior
        from player_game_onpitch
        where date < date '{config.snapshot_date(config.LIVE_YEAR)}'
          and date >= date '{config.snapshot_date(config.LIVE_YEAR)}' - interval 365 day group by 1""").df()
    pool = pool.merge(moves, on="player_id", how="left").fillna({"moves_3y": 0})
    pool = pool.merge(clubs_prior, on="player_id", how="left")
    snapshot = snaps[snaps["snapshot_year"] == config.LIVE_YEAR].copy()
    return LiveModels(growth, rk, pool, snapshot, con)


def club_context(live: LiveModels, club_id: int) -> dict:
    s = live.snapshot[live.snapshot["club_id"] == club_id]
    if s.empty:
        raise ValueError(f"club {club_id} has no league minutes in 2025/26")
    league = s["league_id"].mode().iat[0]
    established = live.con.execute(f"""select p.position, count(*) from (
        select player_id from player_game_onpitch
        where club_id = ? and date < date '{config.snapshot_date(config.LIVE_YEAR)}'
          and date >= date '{config.snapshot_date(config.LIVE_YEAR)}' - interval 365 day
        group by player_id having sum(minutes) >= {risk.ESTABLISHED_MINUTES}
        ) o join players p using (player_id) group by p.position""", [int(club_id)]).fetchall()
    return {"club_id": club_id, "league_id": league, "club_ppg": float(s["club_ppg"].iloc[0]),
            "league_strength": float(live.snapshot.loc[live.snapshot["league_id"] == league, "league_strength"].iloc[0]),
            "established": dict(established)}


def risk_for_club(live: LiveModels, candidates: pd.DataFrame, ctx: dict) -> np.ndarray:
    """P(failure) if each candidate joined the club on 1 July 2026, in the risk model's feature space."""
    x = pd.DataFrame({
        "age": candidates["age"], "height": candidates["height"],
        "log_fee": np.log10(candidates["value_t"] * FEE_TO_VALUE), "fee_to_value": np.log10(FEE_TO_VALUE),
        "minutes_prior": candidates["minutes"], "minutes_share_prior": candidates["minutes_share"],
        "ga90_prior": candidates["ga90"], "on_gd90_prior": candidates["on_gd90"],
        "from_strength": candidates["league_strength"], "to_strength": ctx["league_strength"],
        "league_step": ctx["league_strength"] - candidates["league_strength"],
        "from_club_ppg": candidates["club_ppg"], "to_club_ppg": ctx["club_ppg"],
        "club_step": ctx["club_ppg"] - candidates["club_ppg"],
        "rivals_in_position": candidates["position_group"].map(ctx["established"]).fillna(0),
        "moves_3y": candidates["moves_3y"], "clubs_prior": candidates["clubs_prior"], "from_uncovered": 0.0, "winter": 0.0,
        "position_group": candidates["position_group"], "foot": candidates["foot"],
    }, index=candidates.index)
    return live.risk.predict_proba(x)


@dataclass
class Shortlist:
    table: pd.DataFrame
    weights: decision.AHPResult
    filtered_out: dict
    sensitivity: dict
    weight_method: str = "ahp"


def shortlist(live: LiveModels, club_id: int, line: str, budget_m: float, max_age: float = 26,
              min_share: float = 0.5, judgments: dict | None = None, top: int = 10,
              weights: np.ndarray | list[float] | None = None) -> Shortlist:
    """Constraints first, then dominance, then AHP-weighted TOPSIS (and WSM for comparison)."""
    if line not in set(LINES.values()):
        raise ValueError("unknown squad line")
    if not np.isfinite([budget_m, max_age, min_share]).all() or budget_m < 0 or not 0 <= min_share <= 1 or max_age < 0:
        raise ValueError("budget and maximum age must be nonnegative; minutes share must be in [0, 1]")
    if isinstance(top, bool) or not isinstance(top, (int, np.integer)) or top < 1:
        raise ValueError("top must be a positive integer")
    if weights is not None and judgments is not None:
        raise ValueError("provide direct weights or AHP judgments, not both")
    if weights is None:
        ahp = decision.ahp_weights(decision.ahp_matrix(DEFAULT_JUDGMENTS if judgments is None else judgments, len(CRITERIA)))
        if not ahp.consistent:
            raise ValueError(f"AHP judgments are inconsistent (CR={ahp.cr:.3f} > 0.10); revise the comparisons")
    else:
        w = decision._weights(weights, len(CRITERIA))
        # Direct user priorities: consistency is not an elicitation test for this method.
        ahp = decision.AHPResult(w, float(len(w)), 0.0, 0.0)
    method = "direct" if weights is not None else "ahp"
    ctx = club_context(live, club_id)
    pool = live.pool[live.pool["club_id"] != club_id]
    steps = {"pool": len(pool)}
    c = pool[pool["line"] == line]; steps["position"] = len(c)
    c = c[c["age"] <= max_age]; steps["age"] = len(c)
    c = c[c["fee_m"] <= budget_m]; steps["budget"] = len(c)
    c = c[c["minutes_share"] >= min_share].copy(); steps["regular_starter"] = len(c)
    if c.empty:
        steps["not_dominated"] = 0
        for key in ["risk", "topsis", "wsm", "rank_topsis", "rank_wsm"]:
            c[key] = pd.Series(dtype=float)
        return Shortlist(c, ahp, steps, {}, method)
    c["risk"] = risk_for_club(live, c, ctx)
    keys = [k for k, *_ in CRITERIA]
    benefit = np.array([b for _, _, b, _ in CRITERIA])
    x = c[keys].to_numpy(dtype=float)
    keep = decision.pareto_mask(x, benefit)
    steps["not_dominated"] = int(keep.sum())
    c, x = c[keep].copy(), x[keep]
    t = decision.topsis(x, ahp.weights, benefit)
    c["topsis"] = t.closeness
    c["wsm"] = decision.wsm(x, ahp.weights, benefit)
    c["rank_topsis"] = c["topsis"].rank(ascending=False, method="min").astype(int)
    c["rank_wsm"] = c["wsm"].rank(ascending=False, method="min").astype(int)
    # A stable order keeps sensitivity names aligned when alternatives tie.
    c = c.sort_values("topsis", ascending=False, kind="stable")

    # sensitivity: leader changes as each weight moves from 0 to 1 (others keep their proportions)
    sens = {}
    score = lambda xx, ww, bb: decision.topsis(xx, ww, bb).closeness
    order = np.argsort(-t.closeness, kind="stable")
    for j, (key, label, *_rest) in enumerate(CRITERIA):
        sweep = decision.weight_sweep(score, x[order], ahp.weights, benefit, j)
        changes = decision.leader_changes(sweep)
        names = c["name"].tolist()
        sens[key] = {"label": label, "weight": float(ahp.weights[j]), "grid_step": 0.01,
                     "baseline_leader": names[0], "leader_at_zero": names[sweep[0]["leader"]],
                     "leader_at_one": names[sweep[-1]["leader"]],
                     "changes": [{"at_weight": round(tw, 2), "from": names[a], "to": names[b]} for tw, a, b in changes]}
    return Shortlist(c.head(top), ahp, steps, sens, method)
