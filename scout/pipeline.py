"""Command-line entry point: `python -m scout.pipeline [step ...]`.

Steps run in order; with no arguments everything runs.
  data      build data/processed/football.duckdb and the on-pitch table from data/raw
  quality   write reports/data_quality.{json,md}
  snapshots write artifacts/snapshots.parquet (one row per player × snapshot year)
"""
from __future__ import annotations

import sys
import time

from . import config, db, features, onpitch, quality

STEPS = ["data", "quality", "snapshots"]


def run(step: str) -> None:
    t0 = time.time()
    if step == "data":
        db.build()
        con = db.connect(read_only=False)
        onpitch.build(con)
        con.close()
    elif step == "quality":
        quality.write(db.connect())
    elif step == "snapshots":
        config.ARTIFACTS.mkdir(parents=True, exist_ok=True)
        snaps = features.build_all(db.connect())
        snaps.to_parquet(config.ARTIFACTS / "snapshots.parquet", index=False)
        print(snaps.groupby("snapshot_year").agg(players=("player_id", "size"), with_outcome=("growth", "count")).to_string())
    else:
        raise SystemExit(f"unknown step {step!r}; choose from {STEPS}")
    print(f"[{step}] done in {time.time() - t0:.1f}s")


def main(argv: list[str]) -> None:
    for step in argv or STEPS:
        run(step)


if __name__ == "__main__":
    main(sys.argv[1:])
