"""Squad audit for a club on 1 July 2026: style, depth by line, ageing, contracts and needs.

A line needs reinforcement when it lacks regular starters, relies on players aged 30+, has
contracts running out by mid-2027, or concedes more than the team while those players are on.
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd

from . import config
from .live import LINES, LiveModels

REGULAR_SHARE = 0.40
LINE_ORDER = ["Goalkeeper", "Centre-back", "Full-back", "Central midfield", "Attacking midfield / wing", "Centre-forward"]
# Slots in LINE_ORDER. Unknown formations explicitly fall back to 4-2-3-1.
FORMATION_SLOTS = {
    "4-2-3-1": (1, 2, 2, 2, 3, 1), "4-3-3": (1, 2, 2, 3, 2, 1), "4-4-2": (1, 2, 2, 2, 2, 2),
    "4-1-4-1": (1, 2, 2, 3, 2, 1), "4-3-1-2": (1, 2, 2, 3, 1, 2), "4-4-1-1": (1, 2, 2, 2, 2, 2),
    "4-5-1": (1, 2, 2, 3, 2, 1), "4-1-2-1-2": (1, 2, 2, 3, 1, 2), "4-2-2-2": (1, 2, 2, 2, 2, 2),
    "3-5-2": (1, 3, 2, 3, 0, 2), "3-4-3": (1, 3, 2, 2, 2, 1), "3-4-1-2": (1, 3, 2, 2, 1, 2),
    "3-4-2-1": (1, 3, 2, 2, 2, 1), "3-1-4-2": (1, 3, 2, 3, 0, 2), "5-3-2": (1, 3, 2, 3, 0, 2),
    "5-4-1": (1, 3, 2, 2, 2, 1),
}


def starters(formation: str | None) -> dict[str, int]:
    key = (formation or "").strip().split(" ")[0]
    return dict(zip(LINE_ORDER, FORMATION_SLOTS.get(key, FORMATION_SLOTS["4-2-3-1"])))


def style(con: duckdb.DuckDBPyConnection, club_id: int) -> dict:
    club_id = int(club_id)
    T = config.snapshot_date(config.LIVE_YEAR)
    row = con.execute(f"""
        with g as (
            select case when home_club_id = {club_id} then home_club_formation else away_club_formation end as formation,
                   case when home_club_id = {club_id} then home_club_goals else away_club_goals end as gf,
                   case when home_club_id = {club_id} then away_club_goals else home_club_goals end as ga
            from games join covered_leagues using (competition_id)
            where (home_club_id = {club_id} or away_club_id = {club_id})
              and date >= date '{T}' - interval 365 day and date < date '{T}')
        select mode(formation), count(*), avg(gf), avg(ga),
               avg(case when gf > ga then 3 when gf = ga then 1 else 0 end) from g""").fetchone()
    name = con.execute(f"select name from clubs where club_id = {club_id}").fetchone()
    if not name or not row[1]:
        raise ValueError(f"club {club_id} has no observed league games in the recommendation window")
    formation_key = (row[0] or "").strip().split(" ")[0]
    return {"club": name[0], "formation": row[0], "games": row[1],
            "formation_fallback": formation_key not in FORMATION_SLOTS,
            "goals_for_pg": row[2], "goals_against_pg": row[3], "points_pg": row[4]}


def audit(live: LiveModels, club_id: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    club_id = int(club_id)
    st = style(live.con, club_id)
    slots = starters(st["formation"])
    s = live.snapshot[live.snapshot["club_id"] == club_id].copy()
    if s.empty:
        raise ValueError(f"club {club_id} has no players in the recommendation snapshot")
    # Audit minutes at this club, rather than a winter recruit's total at multiple clubs.
    T = config.snapshot_date(config.LIVE_YEAR)
    own = live.con.execute(f"""select player_id, sum(minutes) as own_minutes,
        sum(goals + assists) / nullif(sum(minutes), 0) * 90 as own_ga90,
        sum(gf_on - ga_on) filter (where complete) /
          nullif(sum(minutes) filter (where complete), 0) * 90 as own_on_gd90
        from player_game_onpitch where club_id = ?
          and date >= date '{T}' - interval 365 day and date < date '{T}' group by 1""", [club_id]).df()
    s = s.merge(own, on="player_id", how="left")
    s["minutes"] = s["own_minutes"]
    s["minutes_share"] = s["minutes"] / (st["games"] * 90)
    s["ga90"] = s["own_ga90"]
    s["on_gd90"] = s["own_on_gd90"]
    contracts = live.con.execute(f"""select player_id, contract_expiration_date from players
                                     where current_club_id = {club_id}""").df()
    s = s.merge(contracts, on="player_id", how="left")
    s["line"] = s["sub_position"].map(LINES)
    pred = live.pool.set_index("player_id")["pred_growth_pct"]
    s["pred_growth_pct"] = s["player_id"].map(pred)
    team_gd90 = (s["club_gd_pg"].iloc[0]) if len(s) else np.nan
    expiring = pd.Timestamp(config.LIVE_YEAR + 1, 6, 30)
    rows = []
    for line in LINE_ORDER:
        d = s[s["line"] == line]
        reg = d[d["minutes_share"] >= REGULAR_SHARE]
        need = 0.0
        missing = max(0, slots[line] - len(reg)); need += 2.0 * missing
        old = int((reg["age"] >= 30).sum()); need += 1.0 * old
        exp = int((pd.to_datetime(reg["contract_expiration_date"]) <= expiring).sum()); need += 1.0 * exp
        weak = float(reg["on_gd90"].mean() - team_gd90) if len(reg) else np.nan
        if len(reg) and weak < -0.15:
            need += 1.0
        if slots[line] == 0:
            need = 0.0
        rows.append({"line": line, "starters_needed": slots[line], "regulars": len(reg),
                     "regulars_aged_30_plus": old, "contracts_to_mid_2027": exp,
                     "avg_age_regulars": round(float(reg["age"].mean()), 1) if len(reg) else None,
                     "on_gd90_vs_team": round(weak, 2) if len(reg) else None, "need_score": need})
    needs = pd.DataFrame(rows).sort_values("need_score", ascending=False, kind="stable")
    players = s[["player_id", "name", "line", "sub_position", "age", "minutes", "minutes_share", "ga90", "on_gd90", "value_t",
                 "pred_growth_pct", "contract_expiration_date"]].sort_values(["line", "minutes"], ascending=[True, False])
    return needs, players


def sell_candidates(players: pd.DataFrame) -> pd.DataFrame:
    """Review for sale: 29+, predicted decline, and low minutes or an expiring recorded contract.

    This heuristic is a discussion prompt, not a measured benefit from selling a player.
    """
    p = players.copy()
    expiring = pd.to_datetime(p["contract_expiration_date"]) <= pd.Timestamp(config.LIVE_YEAR + 1, 6, 30)
    mask = (p["age"] >= 29) & (p["pred_growth_pct"] <= -15) & ((p["minutes_share"] < REGULAR_SHARE) | expiring)
    return p[mask].sort_values("value_t", ascending=False)


def loan_candidates(players: pd.DataFrame) -> pd.DataFrame:
    """Review young fringe players for a development loan; playing time elsewhere is not known."""
    return players[(players["age"] <= 23) & (players["minutes_share"] < 0.20)].sort_values(
        ["age", "minutes"], ascending=[True, True])
