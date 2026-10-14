"""Assignment 4: rank Ward's routine coaching actions with WSM and TOPSIS (Decision Lab)."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import select
from ward.mcdm import ValidationError

from ...db.models import Run
from ...schemas import DecisionIn, WeightsIn
from ...services import decision
from ..deps import DB, CurrentUser, PatientUser, WardDep

router = APIRouter(prefix="/decision", tags=["decision"])


def _invalid(exc: ValidationError) -> HTTPException:
    return HTTPException(422, {"message": "The inputs are not valid, so nothing was ranked.", "errors": exc.errors})


@router.get("/setup")
def setup(user: CurrentUser) -> dict:
    return decision.setup()


@router.post("/analyze")
def analyze(body: DecisionIn, user: CurrentUser) -> dict:
    try:
        return decision.analyze(body)
    except ValidationError as exc:
        raise _invalid(exc) from exc


@router.post("/export")
def export(body: DecisionIn, user: CurrentUser, format: Literal["csv", "json"] = Query("json")) -> Response:
    try:
        content = decision.export(body, format)
    except ValidationError as exc:
        raise _invalid(exc) from exc
    media = "text/csv" if format == "csv" else "application/json"
    return Response(content, media_type=media,
                    headers={"Content-Disposition": f'attachment; filename="ward-decision.{format}"'})


@router.post("/normalize-weights")
def normalize_weights(body: WeightsIn, user: CurrentUser) -> dict:
    try:
        return {"weights": decision.normalized(body.weights)}
    except ValidationError as exc:
        raise _invalid(exc) from exc


@router.get("/context")
def context(user: PatientUser, db: DB, ward: WardDep) -> dict:
    """Decision context derived from the patient's latest Ward analysis (null before the first one)."""
    run = db.scalar(select(Run).where(Run.user_id == user.id).order_by(Run.id.desc()).limit(1))
    if run is None:
        return {"scenario": None, "run": None}
    title = f"From your latest analysis · {run.scenario_id} · {run.analysis_time:%d %b %H:%M}"
    scenario = decision.context_from_run(run.payload, run.decision, ward.ltm.preferences(ward.patient_id), ward.kb, title)
    return {"scenario": scenario, "run": {"id": run.id, "scenario_id": run.scenario_id, "decision": run.decision,
                                          "analysis_time": run.analysis_time.isoformat()}}
