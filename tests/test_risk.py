"""Risk scores for season S may only learn from seasons whose outcomes were complete (<= S - 2)."""
import numpy as np
import pandas as pd
import pytest
import duckdb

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


def test_destination_league_uses_only_matches_before_signing():
    """A club changing leagues after the transfer cannot alter its signing-day features."""
    con = duckdb.connect()
    players = pd.DataFrame({"player_id": [1, 2, 3], "position": ["Midfield"] * 3,
                           "sub_position": ["Central Midfield"] * 3, "foot": ["right"] * 3,
                           "height_in_cm": [180] * 3, "date_of_birth": pd.to_datetime(["1995-01-01"] * 3),
                           "name": ["Candidate", "Destination regular", "Other"]})
    moves = pd.DataFrame({"player_id": [1], "transfer_date": pd.to_datetime(["2019-07-20"]),
                         "from_club_id": [10], "to_club_id": [20], "from_club_name": ["Seller"],
                         "to_club_name": ["Buyer"], "transfer_fee": [2e6], "market_value_in_eur": [9e6]})
    vals = pd.DataFrame({"player_id": [1], "date": pd.to_datetime(["2019-07-01"]), "value_eur": [1e6]})
    matches = pd.DataFrame({"game_id": [1, 2, 3], "player_id": [1, 2, 1], "club_id": [10, 20, 20],
                            "date": pd.to_datetime(["2019-06-01", "2019-06-01", "2019-08-01"]),
                            "competition_id": ["L1", "ES1", "GB1"], "gf_team": [1, 1, 1], "ga_team": [0, 0, 0],
                            "minutes": [90] * 3, "goals": [0] * 3, "assists": [0] * 3,
                            "complete": [True] * 3, "gf_on": [1] * 3, "ga_on": [0] * 3})
    for name, frame in [("players", players), ("transfers", moves), ("valuations", vals), ("player_game_onpitch", matches)]:
        con.register("input_frame", frame)
        con.execute(f"create table {name} as select * from input_frame")
    snapshots = pd.DataFrame({"league_id": ["L1", "ES1", "GB1"], "snapshot_year": [2019] * 3,
                              "league_strength": [6., 7., 8.]})
    before = risk.build_transfers(con, snapshots)
    con.execute("update player_game_onpitch set competition_id='L1' where date > date '2019-07-20'")
    after = risk.build_transfers(con, snapshots)
    assert before.loc[0, "to_league"] == "ES1"
    assert before.loc[0, "to_strength"] == 7.
    assert before.loc[0, "value"] == 1e6  # explicitly dated valuation, not the unversioned estimate
    pd.testing.assert_frame_equal(before[risk.NUMERIC + risk.CATS], after[risk.NUMERIC + risk.CATS])
    con.close()
