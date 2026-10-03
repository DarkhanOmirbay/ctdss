"""Audit trail of access to health data."""
from __future__ import annotations

from fastapi import Request
from sqlalchemy.orm import Session

from ..db.models import AuditLog, User


def audit(db: Session, request: Request | None, user: User | None, action: str,
          target: str | None = None, detail: dict | None = None) -> None:
    ip = request.client.host if request is not None and request.client else None
    db.add(AuditLog(user_id=user.id if user else None, action=action, target=target, detail=detail, ip=ip))
    db.commit()
