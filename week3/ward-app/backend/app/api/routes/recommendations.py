"""User feedback on coaching advice (stored in long-term memory)."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import select

from ...db.models import Run
from ...schemas import FeedbackIn, FeedbackOut
from ...services.audit import audit
from ..deps import DB, PatientUser, WardDep

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.post("/{recommendation_id}/feedback", response_model=FeedbackOut)
def give_feedback(recommendation_id: int, body: FeedbackIn, request: Request, user: PatientUser, db: DB, ward: WardDep):
    rec = ward.ltm.recommendation(recommendation_id)
    if rec is None or rec["user_id"] != user.patient_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recommendation not found.")
    if rec["decision"] != "coaching":
        raise HTTPException(status.HTTP_409_CONFLICT, "Feedback is collected for coaching advice only.")
    run = db.scalar(select(Run).where(Run.recommendation_id == recommendation_id, Run.user_id == user.id))
    meal = run.payload["perception"]["meal"] if run else None
    stored = ward.feedback(recommendation_id, meal["meal_type"] if meal else None, body.response, body.note)
    audit(db, request, user, "feedback", target=f"recommendation:{recommendation_id}",
          detail={"response": body.response, "barriers": stored["barriers"]})
    return FeedbackOut(recommendation_id=recommendation_id, status=body.response,
                       barriers=stored["barriers"], context=stored["context"])
