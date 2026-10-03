"""What Ward remembers about the patient, and the right to be forgotten."""
from __future__ import annotations

from fastapi import APIRouter, Request, Response, status
from sqlalchemy import delete, select

from ...db.models import Escalation, Run
from ...services.audit import audit
from ..deps import DB, PatientUser, SettingsDep, WardDep

router = APIRouter(prefix="/memory", tags=["memory"])


@router.get("")
def memory(user: PatientUser, ward: WardDep) -> dict:
    return ward.memory_view()


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def forget(request: Request, user: PatientUser, db: DB, ward: WardDep, settings: SettingsDep) -> Response:
    """Erase long-term and working memory, stored photos and run history.

    Runs that were escalated to a clinician stay: they are part of the clinical record.
    """
    ward.forget(settings.uploads_dir)
    db.execute(delete(Run).where(Run.user_id == user.id, Run.id.not_in(select(Escalation.run_id))))
    db.commit()
    audit(db, request, user, "memory_forgotten")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
