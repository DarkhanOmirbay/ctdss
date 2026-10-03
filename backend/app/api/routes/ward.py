"""Run the cognitive cycle and read past runs."""
from __future__ import annotations

import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Annotated

import pandas as pd
from fastapi import APIRouter, File, Form, HTTPException, Request, Response, UploadFile, status
from sqlalchemy import select
from ward.memory import recommendations as rec_table

from ...db.models import Escalation, Run
from ...schemas import RunDetail, RunSummary
from ...services.audit import audit
from ...services.uploads import UploadError, save_photo, save_voice
from ...services.ward_service import RunInput, WardInputError
from ..deps import DB, CurrentUser, PatientUser, SettingsDep, WardDep

router = APIRouter(prefix="/ward", tags=["ward"])


@router.post("/runs", response_model=RunDetail, status_code=status.HTTP_201_CREATED)
def create_run(
    request: Request, user: PatientUser, db: DB, ward: WardDep, settings: SettingsDep,
    scenario_id: Annotated[str | None, Form(max_length=16)] = None,
    analysis_time: Annotated[datetime | None, Form()] = None,
    meal_time: Annotated[datetime | None, Form()] = None,
    text: Annotated[str | None, Form(max_length=2000)] = None,
    sleep_hours: Annotated[float | None, Form(ge=0, le=16)] = None,
    consent_media: Annotated[bool, Form()] = False,
    use_scenario_media: Annotated[bool, Form()] = True,
    photo: Annotated[UploadFile | None, File()] = None,
    voice: Annotated[UploadFile | None, File()] = None,
):
    """Input → Perception → Attention → Memory → Knowledge → Output for the signed-in patient."""
    with tempfile.TemporaryDirectory(prefix="ward-") as tmp:
        workdir = Path(tmp)
        try:
            photo_path = save_photo(photo, workdir, settings.max_photo_bytes) if photo and photo.filename else None
            voice_path = save_voice(voice, workdir, settings.max_voice_bytes) if voice and voice.filename else None
        except UploadError as exc:
            raise HTTPException(422, str(exc)) from exc
        if photo_path is not None and consent_media:  # keep the raw photo only with consent
            keep_dir = settings.uploads_dir / ward.patient_id
            keep_dir.mkdir(parents=True, exist_ok=True)
            photo_path = Path(shutil.move(str(photo_path), keep_dir / photo_path.name))
        try:
            outcome = ward.run(RunInput(
                scenario_id=scenario_id or None,
                analysis_time=pd.Timestamp(analysis_time) if analysis_time else None,
                meal_time=pd.Timestamp(meal_time) if meal_time else None,
                text=text, sleep_hours=sleep_hours, consent_media=consent_media,
                use_scenario_media=use_scenario_media), photo_path, voice_path)
        except WardInputError as exc:
            raise HTTPException(422, str(exc)) from exc

    out = outcome.payload["output"]
    run = Run(user_id=user.id, patient_id=ward.patient_id, scenario_id=outcome.scenario_id,
              analysis_time=outcome.analysis_time.to_pydatetime(), decision=out["decision"], action=out["action"],
              recommendation_id=out["recommendation_id"], payload=outcome.payload, highlight=outcome.highlight)
    db.add(run)
    db.flush()
    escalation = None
    if outcome.clinician_pdf is not None:
        summary = out["clinician_summary"]
        escalation = Escalation(run_id=run.id, patient_id=ward.patient_id, status="open", pdf=outcome.clinician_pdf,
                                reason=summary.get("reason for escalation", out["decision"]), summary=summary)
        db.add(escalation)
    db.commit()
    audit(db, request, user, "ward_run", target=f"run:{run.id}",
          detail={"scenario": outcome.scenario_id, "decision": out["decision"], "escalated": escalation is not None})
    return RunDetail(id=run.id, created_at=run.created_at, escalation_id=escalation.id if escalation else None,
                     payload=run.payload)


@router.get("/runs", response_model=list[RunSummary])
def list_runs(user: PatientUser, db: DB, limit: int = 20):
    runs = db.scalars(select(Run).where(Run.user_id == user.id).order_by(Run.id.desc()).limit(min(max(limit, 1), 100))).all()
    rec_ids = [r.recommendation_id for r in runs if r.recommendation_id]
    statuses = dict(db.execute(select(rec_table.c.id, rec_table.c.status).where(rec_table.c.id.in_(rec_ids))).all()) if rec_ids else {}
    escalations = dict(db.execute(select(Escalation.run_id, Escalation.id).where(
        Escalation.run_id.in_([r.id for r in runs]))).all()) if runs else {}
    return [RunSummary(id=r.id, created_at=r.created_at, scenario_id=r.scenario_id, analysis_time=r.analysis_time,
                       decision=r.decision, action=r.action, recommendation_id=r.recommendation_id,
                       message=r.payload["output"]["message"], status=statuses.get(r.recommendation_id),
                       escalation_id=escalations.get(r.id)) for r in runs]


def _visible_run(db, user, run_id: int) -> Run:
    run = db.get(Run, run_id)
    allowed = run is not None and (run.user_id == user.id or (
        user.role == "clinician" and db.scalar(select(Escalation.id).where(Escalation.run_id == run_id)) is not None))
    if not allowed:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Run not found.")
    return run


@router.get("/runs/{run_id}", response_model=RunDetail)
def get_run(run_id: int, user: CurrentUser, db: DB):
    run = _visible_run(db, user, run_id)
    esc = db.scalar(select(Escalation.id).where(Escalation.run_id == run.id))
    return RunDetail(id=run.id, created_at=run.created_at, escalation_id=esc, payload=run.payload)


@router.get("/runs/{run_id}/graph.png")
def run_graph(run_id: int, user: CurrentUser, db: DB, ward: WardDep) -> Response:
    run = _visible_run(db, user, run_id)
    return Response(ward.graph_png(run.highlight), media_type="image/png",
                    headers={"Cache-Control": "private, max-age=3600"})
