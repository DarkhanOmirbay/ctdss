"""On-pitch goals: team goals scored and conceded while each player was on the field.

Transfermarkt has no passes or tackles, so goals/assists alone would ignore defenders. Knowing when
each player was on the pitch (start → substitution, red card or full time) and when goals fell lets
us compute an on-pitch goal difference for every player, defenders and goalkeepers included.

Rules: a starter is on from minute 0; a substitute from the minute he came on. A player leaves at
his substitution or red card, otherwise he stays until the end (stoppage time included). A goal at
minute m counts while start < m <= end. Own goals are credited to the benefiting team (checked
against final scores). Games whose goal events do not add up to the final score are marked
incomplete and excluded from on-pitch rates.
"""
from __future__ import annotations

import duckdb


def build(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
    create or replace table player_game_onpitch as
    with league_games as (
        select g.* from games g join covered_leagues c using (competition_id)
    ),
    goal_events as (
        select game_id, club_id, minute from events where type = 'Goals' and club_id is not null
    ),
    complete as (
        select g.game_id,
               coalesce(count(e.minute), 0) = g.home_club_goals + g.away_club_goals as complete
        from league_games g left join goal_events e using (game_id)
        group by g.game_id, g.home_club_goals, g.away_club_goals
    ),
    sub_in as (
        select game_id, player_in_id as player_id, min(minute) as m from events
        where type = 'Substitutions' and player_in_id is not null group by 1, 2
    ),
    sub_out as (
        select game_id, player_id, min(minute) as m from events
        where type = 'Substitutions' and player_id is not null group by 1, 2
    ),
    sent_off as (
        select game_id, player_id, min(minute) as m from events
        where type = 'Cards' and (description ilike '%red card%' or description ilike '%second yellow%')
        group by 1, 2
    ),
    intervals as (
        select a.game_id, a.player_id, a.player_club_id as club_id, a.date, g.competition_id,
               a.minutes_played as minutes, a.goals, a.assists, a.yellow_cards, a.red_cards,
               coalesce(si.m, 0) as start_min,
               least(coalesce(so.m, 999), coalesce(r.m, 999)) as end_min,
               case when a.player_club_id = g.home_club_id then g.home_club_goals else g.away_club_goals end as gf_team,
               case when a.player_club_id = g.home_club_id then g.away_club_goals else g.home_club_goals end as ga_team,
               c.complete
        from appearances a
        join league_games g using (game_id)
        join complete c using (game_id)
        left join sub_in si on si.game_id = a.game_id and si.player_id = a.player_id
        left join sub_out so on so.game_id = a.game_id and so.player_id = a.player_id
        left join sent_off r on r.game_id = a.game_id and r.player_id = a.player_id
    )
    select i.game_id, i.player_id, i.club_id, i.date, i.competition_id, i.minutes, i.goals, i.assists,
           i.yellow_cards, i.red_cards, i.gf_team, i.ga_team, i.complete,
           count(e.minute) filter (where e.club_id = i.club_id and e.minute > i.start_min and e.minute <= i.end_min) as gf_on,
           count(e.minute) filter (where e.club_id <> i.club_id and e.minute > i.start_min and e.minute <= i.end_min) as ga_on
    from intervals i left join goal_events e using (game_id)
    group by all
    """)


if __name__ == "__main__":
    from . import db
    con = db.connect(read_only=False)
    build(con)
    print(con.execute("""select count(*) rows, avg(complete::int) complete_share,
        sum(gf_on) gf_on, sum(gf_team) gf_team from player_game_onpitch""").fetchall())
