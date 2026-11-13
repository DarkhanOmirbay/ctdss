"""Local scouting demo: ``python -m scout.api`` (http://127.0.0.1:8005)."""
from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import date, datetime
import json
import math
from threading import RLock

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator

from . import config, db, decision, live, squad

DEFAULT_CLUB_ID = 1025  # Bologna: an illustrative budget-limited scouting case.
ASSUMPTIONS = [
    "Historical scouting exercise at 1 July 2026; this is not a current transfer recommendation.",
    "Fees equal the last observed market value as a scenario assumption; wages, agent fees and availability are unknown.",
    "Risk means less than 30% of the destination club's observed league minutes within 365 days; it is not a measure of talent.",
    "Squads are players last observed playing league football for that club in 2025/26, not verified registrations.",
    "On-pitch output and league level are proxies, not causal player impact or detailed tactical fit.",
    "TOPSIS and WSM are relative preference scores, not success probabilities. Weights express user judgments.",
]


def clean_json(value):
    """Standards-compliant JSON, including numpy values and absent measurements."""
    if isinstance(value, dict):
        return {str(k): clean_json(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [clean_json(v) for v in value]
    if isinstance(value, (date, datetime, pd.Timestamp)):
        return None if pd.isna(value) else value.isoformat()
    if isinstance(value, np.generic):
        return clean_json(value.item())
    if value is None or value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, Exception):
        return str(value)
    return value


class ShortlistRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    club_id: int = Field(default=DEFAULT_CLUB_ID, gt=0)
    line: str = "Central midfield"
    budget_m: float = Field(default=10, gt=0, le=500)
    max_age: float = Field(default=26, ge=17, le=34)
    min_share: float = Field(default=0.5, ge=0, le=1)
    weights: list[float] | None = Field(default=None, min_length=6, max_length=6)

    @field_validator("line")
    @classmethod
    def known_line(cls, value):
        if value not in squad.LINE_ORDER:
            raise ValueError("Choose a listed squad line")
        return value

    @field_validator("weights")
    @classmethod
    def valid_weights(cls, values):
        if values is not None and (any(not math.isfinite(v) or v < 0 for v in values)
                                   or not math.isclose(sum(values), 1.0, abs_tol=1e-8)):
            raise ValueError("Weights must be finite, nonnegative and sum to one")
        return values


def load_models():
    required = [config.DB_PATH] + [config.ARTIFACTS / f"{name}.parquet"
                                   for name in ("snapshots", "modelling", "transfers")]
    if any(not path.exists() for path in required):
        raise FileNotFoundError("Data artifacts are missing. Run python scripts/download_data.py and python -m scout.pipeline first.")
    con = db.connect()
    try:
        return live.train(con)
    except Exception:
        con.close()
        raise


def create_app(loader=load_models):
    lock = RLock()  # A single DuckDB connection is shared by local requests.

    @asynccontextmanager
    async def lifespan(app):
        app.state.models = None
        app.state.load_error = None
        try:
            app.state.models = loader()
        except FileNotFoundError as exc:
            app.state.load_error = str(exc)
        yield
        if app.state.models is not None:
            app.state.models.con.close()

    app = FastAPI(title="Moneyball AI", version="1.0.0", lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request, exc):
        return JSONResponse(status_code=422, content={"detail": clean_json(exc.errors())})

    def models():
        if app.state.models is None:
            raise HTTPException(503, app.state.load_error or "Models are not ready")
        return app.state.models

    def records(frame):
        return clean_json(frame.to_dict(orient="records"))

    @app.get("/api/health")
    def health():
        m = models()
        return {"status": "ready", "snapshot_date": str(config.snapshot_date(config.LIVE_YEAR)), "pool": len(m.pool)}

    @app.get("/api/meta")
    def meta():
        with lock:
            m = models()
            clubs = m.con.execute("select club_id, name from clubs order by name").df()
            clubs = clubs[clubs.club_id.isin(m.snapshot.club_id)]
            ahp = decision.ahp_weights(decision.ahp_matrix(live.DEFAULT_JUDGMENTS, len(live.CRITERIA)))
            return clean_json({"snapshot_date": str(config.snapshot_date(config.LIVE_YEAR)),
                               "data_end": str(config.DATA_END), "default_club_id": DEFAULT_CLUB_ID,
                               "clubs": records(clubs), "lines": squad.LINE_ORDER,
                               "criteria": [dict(zip(("key", "label", "benefit", "unit"), c)) for c in live.CRITERIA],
                               "default_weights": ahp.weights, "assumptions": ASSUMPTIONS})

    @app.get("/api/club/{club_id}")
    def club(club_id: int):
        with lock:
            m = models()
            try:
                live.club_context(m, club_id)
            except ValueError as exc:
                raise HTTPException(404, str(exc)) from exc
            needs, players = squad.audit(m, club_id)
            return clean_json({"style": squad.style(m.con, club_id), "needs": records(needs),
                               "players": records(players), "sell_candidates": records(squad.sell_candidates(players)),
                               "loan_candidates": records(squad.loan_candidates(players)),
                               "assumptions": ASSUMPTIONS})

    @app.post("/api/shortlist")
    def shortlist(request: ShortlistRequest):
        with lock:
            m = models()
            args = request.model_dump(exclude={"budget_m"})
            try:
                result = live.shortlist(m, budget_m=request.budget_m, **args)
                reduced = live.shortlist(m, budget_m=request.budget_m * 0.8, **args)
            except ValueError as exc:
                raise HTTPException(422, str(exc)) from exc
            base_leader = None if result.table.empty else int(result.table.iloc[0].player_id)
            reduced_leader = None if reduced.table.empty else int(reduced.table.iloc[0].player_id)
            return clean_json({"candidates": records(result.table),
                               "weights": {"values": result.weights.weights, "cr": result.weights.cr,
                                           "consistent": result.weights.consistent,
                                           "method": "direct" if request.weights is not None else "AHP"},
                               "filtered_out": result.filtered_out, "sensitivity": result.sensitivity,
                               "comparison": {"reduced_budget_m": request.budget_m * 0.8,
                                              "candidates": records(reduced.table),
                                              "leader_changed": base_leader != reduced_leader},
                               "assumptions": ASSUMPTIONS})

    @app.get("/api/evidence")
    def evidence():
        try:
            return clean_json({key: json.loads((config.REPORTS / filename).read_text())
                               for key, filename in (("growth", "results.json"), ("risk", "risk_results.json"),
                                                     ("quality", "data_quality.json"))})
        except FileNotFoundError as exc:
            raise HTTPException(503, "Evidence is missing; run python -m scout.pipeline") from exc

    web = config.ROOT / "web"
    if web.exists():
        app.mount("/assets", StaticFiles(directory=web), name="assets")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(web / "index.html")

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("scout.api:app", host="127.0.0.1", port=8005)
