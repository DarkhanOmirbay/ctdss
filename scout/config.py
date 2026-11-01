"""Paths and modelling constants shared by the whole pipeline."""
from __future__ import annotations

from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DB_PATH = PROCESSED / "football.duckdb"
ARTIFACTS = ROOT / "artifacts"          # trained models, snapshot tables, metrics (generated)
REPORTS = ROOT / "reports"              # figures and result tables for the write-up

# Collection stopped in July 2026: games end on 2026-07-06, market values on 2026-06-12.
# Records dated after the last collected game cannot have happened yet and are dropped.
COLLECTION_END = date(2026, 7, 6)
DATA_END = date(2026, 6, 12)

# Snapshots are taken on 1 July, the start of the summer transfer window. Features use only the
# 365 days before the snapshot; the outcome is the market value up to 365 days after it.
SNAPSHOT_YEARS = list(range(2015, 2026))      # 2015 … 2025 have a full 12-month outcome
LIVE_YEAR = 2026                              # recommendation snapshot: features only, no outcome
TRAIN_YEARS = list(range(2015, 2023))         # 2015 … 2022
VALID_YEARS = [2023]                          # model selection
TEST_YEARS = [2024, 2025]                     # untouched until the final evaluation

WINDOW_DAYS = 365
MIN_MINUTES = 900            # ~10 full league games: below this, per-90 rates are unstable
MIN_VALUE_EUR = 200_000      # tiny market values are coarse estimates
AGE_RANGE = (17, 34)
OUTCOME_MIN_LAG_DAYS = 120   # a "next" valuation must be at least 4 months after the snapshot

# A transfer "fails" when the player gets less than this share of the buying club's league minutes
# in the 12 months after the move.
FAILURE_MINUTES_SHARE = 0.30


def snapshot_date(year: int) -> date:
    return date(year, 7, 1)
