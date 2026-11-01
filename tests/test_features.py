"""Snapshot features must not depend on anything dated on or after the snapshot (no leakage)."""
import shutil

import duckdb
import numpy as np
import pandas as pd
import pytest

from scout import config, features

YEAR = 2024
OUTCOME_COLUMNS = {"value_next", "value_next_date", "growth"}


@pytest.fixture(scope="module")
def full():
    con = duckdb.connect(str(config.DB_PATH), read_only=True)
    yield features.build_snapshot(con, YEAR)
    con.close()


@pytest.fixture(scope="module")
def truncated(tmp_path_factory):
    """The same database with every match, event and transfer on or after T deleted.

    Valuations after T are kept only because they carry the outcome; features may not use them.
    """
    path = tmp_path_factory.mktemp("db") / "truncated.duckdb"
    shutil.copy(config.DB_PATH, path)
    T = f"date '{config.snapshot_date(YEAR):%Y-%m-%d}'"
    con = duckdb.connect(str(path))
    for table, col in [("player_game_onpitch", "date"), ("appearances", "date"), ("games", "date"),
                       ("events", "date"), ("transfers", "transfer_date")]:
        con.execute(f"delete from {table} where {col} >= {T}")
    yield features.build_snapshot(con, YEAR)
    con.close()


def test_features_identical_without_future_records(full, truncated):
    cols = [c for c in full.columns if c not in OUTCOME_COLUMNS]
    a = full[cols].sort_values("player_id").reset_index(drop=True)
    b = truncated[cols].sort_values("player_id").reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b, check_dtype=False)


def test_window_and_outcome_dates(full):
    T = pd.Timestamp(config.snapshot_date(YEAR))
    nxt = pd.to_datetime(full["value_next_date"].dropna())
    assert (nxt > T + pd.Timedelta(days=config.OUTCOME_MIN_LAG_DAYS)).all()
    assert (nxt <= T + pd.Timedelta(days=config.WINDOW_DAYS)).all()


def test_rates_are_sane(full):
    s = features.modelling_sample(full)
    assert s["minutes"].min() >= config.MIN_MINUTES
    assert s["minutes_share"].between(0, 1.0001).all()
    assert (s["ga90"] >= 0).all() and s["ga90"].max() < 3
    assert np.isclose(s["growth"], np.log10(s["value_next"] / s["value_t"]), equal_nan=True).all()


def test_feature_only_snapshot_hides_labels_even_when_future_data_exists():
    with duckdb.connect(str(config.DB_PATH), read_only=True) as con:
        s = features.build_snapshot(con, YEAR, with_outcome=False)
    assert s["growth"].isna().all()
    assert "value_next" not in s and "value_next_date" not in s
