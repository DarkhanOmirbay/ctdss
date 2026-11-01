"""Command-line entry point: `python -m scout.pipeline [step ...]`.

Steps run in order; with no arguments everything runs.
  data      build data/processed/football.duckdb and the on-pitch table from data/raw
  quality   write reports/data_quality.{json,md}
  snapshots write artifacts/snapshots.parquet (one row per player × snapshot year)
  models    modelling sample with the cross-fitted fair-value gap → artifacts/modelling.parquet
  evaluate  walk-forward scores for the validation and test years → reports/results.json, figures
  risk      transfer-failure dataset and strict time-split evaluation → reports/risk_results.json
  case      Bologna shortlist, squad audit and preference/budget scenarios → reports/case_study.*
"""
from __future__ import annotations

import sys
import time

import pandas as pd

from . import config, db, evaluate, features, onpitch, quality, report, risk

STEPS = ["data", "quality", "snapshots", "models", "evaluate", "risk", "case"]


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
    elif step == "models":
        df = evaluate.prepare(pd.read_parquet(config.ARTIFACTS / "snapshots.parquet"))
        df.to_parquet(config.ARTIFACTS / "modelling.parquet", index=False)
        print(df.groupby("snapshot_year").size().to_string())
    elif step == "evaluate":
        df = pd.read_parquet(config.ARTIFACTS / "modelling.parquet")
        valid = pd.concat([evaluate.score_year(df, y) for y in config.VALID_YEARS])
        test = pd.concat([evaluate.score_year(df, y) for y in config.TEST_YEARS])
        test.to_parquet(config.ARTIFACTS / "scored_test.parquet", index=False)
        out = report.write(df, valid, test)
        for name in ("validation", "test"):
            print(f"\n== {name} {out[name]['years']}")
            print(pd.DataFrame(out[name]["regression"]).to_string(index=False))
            print(pd.DataFrame(out[name]["topk_mean"]).to_string(index=False))
            print({k: v for k, v in out[name]["gap_hypothesis"].items() if k != "deciles"})
        print({k: v for k, v in out["test"].items() if k.startswith("bootstrap")})
    elif step == "risk":
        t = risk.build_transfers(db.connect(), pd.read_parquet(config.ARTIFACTS / "snapshots.parquet"))
        t.to_parquet(config.ARTIFACTS / "transfers.parquet", index=False)
        out = report.write_risk(risk.evaluation(t))
        for name in ("validation", "test"):
            print(name, {k: round(v["auc"], 4) for k, v in out[name]["metrics"].items()})
        print(out["test"]["avoid_riskiest_20pct"])
    elif step == "case":
        from . import case_study
        case_study.write()
    else:
        raise SystemExit(f"unknown step {step!r}; choose from {STEPS}")
    print(f"[{step}] done in {time.time() - t0:.1f}s")


def main(argv: list[str]) -> None:
    for step in argv or STEPS:
        run(step)


if __name__ == "__main__":
    main(sys.argv[1:])
