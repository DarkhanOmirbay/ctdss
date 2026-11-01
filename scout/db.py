"""Build data/processed/football.duckdb from the raw CSVs, with cleaned, typed tables.

Cleaning decisions (each is reported by scout.quality):
- only first-tier domestic leagues that have match appearances are "covered";
- transfers dated after the last collected game are dropped (they cannot have happened yet);
- exact duplicate rows are removed;
- valuations of 0 are treated as missing.
"""
from __future__ import annotations

import duckdb

from . import config

RAW_TABLES = ["competitions", "clubs", "club_games", "players", "games", "appearances",
              "player_valuations", "transfers", "game_events"]


def connect(read_only: bool = True) -> duckdb.DuckDBPyConnection:
    return duckdb.connect(str(config.DB_PATH), read_only=read_only)


def build(verbose: bool = True) -> None:
    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    if config.DB_PATH.exists():
        config.DB_PATH.unlink()
    con = duckdb.connect(str(config.DB_PATH))
    for t in RAW_TABLES:
        con.execute(f"create table raw_{t} as select * from read_csv_auto('{config.RAW / (t + '.csv.gz')}', sample_size=-1)")
    con.execute(f"""
    create table covered_leagues as
    select c.competition_id, c.name, c.country_name
    from raw_competitions c
    where c.type = 'domestic_league' and c.sub_type = 'first_tier'
      and exists (select 1 from raw_appearances a where a.competition_id = c.competition_id);

    create table games as select distinct * from raw_games;
    create table appearances as
      select distinct * exclude (appearance_id) from raw_appearances where minutes_played > 0;
    create table players as select * from raw_players;
    create table valuations as
      select distinct player_id, date, market_value_in_eur as value_eur, current_club_id as club_id
      from raw_player_valuations where market_value_in_eur > 0;
    create table transfers as
      select distinct * from raw_transfers where transfer_date <= date '{config.COLLECTION_END:%Y-%m-%d}';
    create table events as select * from raw_game_events;
    create table club_games as select * from raw_club_games;
    create table clubs as select * from raw_clubs;
    create table competitions as select * from raw_competitions;
    """)
    for t in RAW_TABLES:
        con.execute(f"drop table raw_{t}")
    if verbose:
        for t in ["covered_leagues", "games", "appearances", "players", "valuations", "transfers", "events"]:
            print(f"{t:16s} {con.execute(f'select count(*) from {t}').fetchone()[0]:>10,}")
    con.close()


if __name__ == "__main__":
    build()
