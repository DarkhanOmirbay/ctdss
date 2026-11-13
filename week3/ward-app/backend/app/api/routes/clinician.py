"""Clinician interface: escalations that left the autonomous pathway, their PDF summaries and the audit trail."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException, Query, Request, Response, status
from sqlalchemy import select

from ...db.models import AuditLog, Escalation, Run, User, utcnow
from ...schemas import AuditEntry, EscalationDetail, EscalationSummary
from ...services.audit import audit
from ..deps import DB, ClinicianUser

router = APIRouter(prefix="/clinician", tags=["clinician"])


def _summary(esc: Escalation, run: Run) -> dict:
    return {"id": esc.id, "run_id": esc.run_id, "patient_id": esc.patient_id, "reason": esc.reason,
            "status": esc.status, "created_at": esc.created_at, "reviewed_at": esc.reviewed_at,
            "analysis_time": run.analysis_time}


def _get(db, escalation_id: int) -> tuple[Escalation, Run]:
    esc = db.get(Escalation, escalation_id)
    if esc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Escalation not found.")
    return esc, db.get(Run, esc.run_id)


@router.get("/escalations", response_model=list[EscalationSummary])
def list_escalations(user: ClinicianUser, db: DB,
                     status_filter: Literal["open", "reviewed", "all"] = Query("all", alias="status")):
    q = select(Escalation, Run).join(Run, Run.id == Escalation.run_id).order_by(Escalation.id.desc())
    if status_filter != "all":
        q = q.where(Escalation.status == status_filter)
    return [_summary(esc, run) for esc, run in db.execute(q).all()]


@router.get("/escalations/{escalation_id}", response_model=EscalationDetail)
def get_escalation(escalation_id: int, request: Request, user: ClinicianUser, db: DB):
    esc, run = _get(db, escalation_id)
    audit(db, request, user, "view_escalation", target=f"escalation:{esc.id}")
    out = run.payload["output"]
    return {**_summary(esc, run), "summary": esc.summary, "message": out["message"],
            "explanation": out["explanation"], "window": run.payload["perception"]["window"]}


@router.get("/escalations/{escalation_id}/pdf")
def escalation_pdf(escalation_id: int, request: Request, user: ClinicianUser, db: DB) -> Response:
    esc, _ = _get(db, escalation_id)
    audit(db, request, user, "download_pdf", target=f"escalation:{esc.id}")
    return Response(esc.pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="ward-escalation-{esc.id}.pdf"'})


@router.post("/escalations/{escalation_id}/review", response_model=EscalationSummary)
def review_escalation(escalation_id: int, request: Request, user: ClinicianUser, db: DB):
    esc, run = _get(db, escalation_id)
    esc.status, esc.reviewed_at, esc.reviewed_by = "reviewed", utcnow(), user.id
    db.commit()
    audit(db, request, user, "review_escalation", target=f"escalation:{esc.id}")
    return _summary(esc, run)


@router.get("/audit", response_model=list[AuditEntry])
def audit_trail(user: ClinicianUser, db: DB, limit: int = 50):
    q = (select(AuditLog, User.username).outerjoin(User, User.id == AuditLog.user_id)
         .order_by(AuditLog.id.desc()).limit(min(max(limit, 1), 200)))
    return [{"id": a.id, "created_at": a.created_at, "username": name, "action": a.action, "target": a.target,
             "detail": a.detail} for a, name in db.execute(q).all()]
