"""Point-in-time player snapshots: what a scout could know on date T, and what happened next.

Every feature is computed from records dated strictly before T (the 365-day window W = [T-365, T)
and the previous window P = [T-730, T-365)). The outcome columns (value_next, growth) come from the
following 365 days and are never used as inputs. Static profile fields (position, foot, height,
date of birth) are taken from the current player table; they rarely change, which is noted as a
limitation. Contract dates and international caps are current values only and are deliberately
NOT used for historical snapshots, because they would leak future information.
"""
from __future__ import annotations

from datetime import date, timedelta

import duckdb
import numpy as np
import pandas as pd

from . import config

EUROPE = ("CL", "EL", "UCOL")


def _d(x: date) -> str:
    return f"date '{x:%Y-%m-%d}'"


def build_snapshot(con: duckdb.DuckDBPyConnection, year: int, with_outcome: bool = True) -> pd.DataFrame:
    T = config.snapshot_date(year)
    w0, p0 = T - timedelta(days=config.WINDOW_DAYS), T - timedelta(days=2 * config.WINDOW_DAYS)
    n1, n2 = T + timedelta(days=config.OUTCOME_MIN_LAG_DAYS), T + timedelta(days=config.WINDOW_DAYS)
    europe = ", ".join(f"'{c}'" for c in EUROPE)

    df = con.execute(f"""
    with w as (
        select * from player_game_onpitch where date >= {_d(w0)} and date < {_d(T)}
    ),
    per_club as (            -- player × club inside the window
        select player_id, club_id,
               sum(minutes) as minutes, count(*) as games, sum(goals) as goals, sum(assists) as assists,
               sum(yellow_cards) as yellows, sum(red_cards) as reds,
               sum(minutes) filter (where complete) as minutes_c,
               sum(gf_on) filter (where complete) as gf_on, sum(ga_on) filter (where complete) as ga_on,
               max(date) as last_date
        from w group by 1, 2
    ),
    club_tot as (            -- each club's league totals inside the window
        select g.club_id, count(*) as club_games, sum(g.gf) as club_gf, sum(g.ga) as club_ga,
               sum(case when g.gf > g.ga then 3 when g.gf = g.ga then 1 else 0 end) as club_points
        from (select distinct game_id, club_id, gf_team as gf, ga_team as ga from w) g
        group by 1
    ),
    per_player as (
        select pc.player_id,
               sum(pc.minutes) as minutes, sum(pc.games) as games, sum(pc.goals) as goals,
               sum(pc.assists) as assists, sum(pc.yellows) as yellows, sum(pc.reds) as reds,
               sum(pc.minutes_c) as minutes_c, sum(pc.gf_on) as gf_on, sum(pc.ga_on) as ga_on,
               sum(ct.club_games) * 90 as club_minutes,
               sum(ct.club_gf) - sum(pc.gf_on) as gf_off, sum(ct.club_ga) - sum(pc.ga_on) as ga_off,
               arg_max(pc.club_id, pc.last_date) as club_id
        from per_club pc join club_tot ct using (club_id)
        group by 1
    ),
    club_league as (         -- league of each club in the window
        select club_id, arg_max(competition_id, n) as league_id from
          (select club_id, competition_id, count(*) n from w group by 1, 2) group by 1
    ),
    prev as (
        select player_id, sum(minutes) as minutes_prev, sum(goals) + sum(assists) as ga_prev
        from player_game_onpitch where date >= {_d(p0)} and date < {_d(w0)} group by 1
    ),
    eur as (
        select player_id, sum(minutes_played) as europe_minutes
        from appearances where competition_id in ({europe}) and date >= {_d(w0)} and date < {_d(T)}
        group by 1
    ),
    val as (
        select player_id,
               arg_max(value_eur, date) filter (where date <= {_d(T)} and date > {_d(w0)}) as value_t,
               arg_max(value_eur, date) filter (where date <= {_d(w0)} and date > {_d(p0)}) as value_prev,
               max(value_eur) filter (where date <= {_d(T)}) as value_peak,
               arg_max(value_eur, date) filter (where date > {_d(n1)} and date <= {_d(n2)}) as value_next,
               max(date) filter (where date > {_d(n1)} and date <= {_d(n2)}) as value_next_date
        from valuations group by 1
    )
    select {year} as snapshot_year, pp.*, cl.league_id,
           ct.club_points / ct.club_games as club_ppg,
           (ct.club_gf - ct.club_ga) / ct.club_games as club_gd_pg,
           coalesce(prev.minutes_prev, 0) as minutes_prev, coalesce(prev.ga_prev, 0) as ga_prev,
           coalesce(eur.europe_minutes, 0) as europe_minutes,
           v.value_t, v.value_prev, v.value_peak, v.value_next, v.value_next_date,
           p.name, p.position, p.sub_position, p.foot, p.height_in_cm as height,
           date_diff('day', p.date_of_birth, {_d(T)}) / 365.25 as age,
           p.country_of_citizenship as nationality
    from per_player pp
    join players p using (player_id)
    left join club_league cl on cl.club_id = pp.club_id
    left join club_tot ct on ct.club_id = pp.club_id
    left join prev using (player_id)
    left join eur using (player_id)
    left join val v using (player_id)
    """).df()

    df = _derive(df)
    df = _add_league_strength(df)
    if not with_outcome:
        df = df.drop(columns=["value_next", "value_next_date"])
        df["growth"] = np.nan
    return df


def _derive(df: pd.DataFrame) -> pd.DataFrame:
    # plain floats: nullable integer columns hold 0 behind missing values, which log10 warns about
    ids = {"player_id", "club_id", "snapshot_year"}
    num = [c for c in df.select_dtypes("number").columns if c not in ids]
    df[num] = df[num].astype("float64")
    per90 = lambda x, m: np.where(m > 0, x / m * 90, np.nan)
    df["minutes_share"] = df["minutes"] / df["club_minutes"]
    df["goals90"] = per90(df["goals"], df["minutes"])
    df["assists90"] = per90(df["assists"], df["minutes"])
    df["ga90"] = per90(df["goals"] + df["assists"], df["minutes"])
    df["cards90"] = per90(df["yellows"] + 3 * df["reds"], df["minutes"])
    df["on_gd90"] = per90(df["gf_on"] - df["ga_on"], df["minutes_c"])
    off_minutes = df["club_minutes"] - df["minutes_c"]
    df["off_gd90"] = per90(df["gf_off"] - df["ga_off"], off_minutes.where(off_minutes >= 270))
    df["on_off_gd90"] = df["on_gd90"] - df["off_gd90"]
    df["ga90_prev"] = per90(df["ga_prev"], df["minutes_prev"])
    df["minutes_trend"] = df["minutes"] - df["minutes_prev"]
    df["log_value"] = np.log10(df["value_t"])
    df["value_trend"] = np.log10(df["value_t"] / df["value_prev"])
    df["value_vs_peak"] = np.log10(df["value_t"] / df["value_peak"])
    df["growth"] = np.log10(df["value_next"] / df["value_t"]) if "value_next" in df else np.nan
    df["position_group"] = df["position"].replace({"Missing": None})
    return df


def _add_league_strength(df: pd.DataFrame) -> pd.DataFrame:
    """League strength at T: median log10 value of its regulars (>= MIN_MINUTES) valued at T."""
    regulars = df[(df["minutes"] >= config.MIN_MINUTES) & df["value_t"].notna()]
    strength = regulars.groupby("league_id")["log_value"].median().rename("league_strength")
    return df.join(strength, on="league_id")


def modelling_sample(df: pd.DataFrame) -> pd.DataFrame:
    """Players with enough minutes, a current market value and a plausible age."""
    lo, hi = config.AGE_RANGE
    keep = (
        (df["minutes"] >= config.MIN_MINUTES)
        & (df["value_t"] >= config.MIN_VALUE_EUR)
        & df["age"].between(lo, hi)
        & df["position_group"].notna()
    )
    return df[keep].copy()


def build_all(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    frames = [build_snapshot(con, y) for y in config.SNAPSHOT_YEARS]
    frames.append(build_snapshot(con, config.LIVE_YEAR, with_outcome=False))
    return pd.concat(frames, ignore_index=True)
