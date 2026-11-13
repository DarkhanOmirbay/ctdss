"""Liveness / readiness."""
from __future__ import annotations

from fastapi import APIRouter, Request
from sqlalchemy import text

router = APIRouter(tags=["health"])


@router.get("/health")
def health(request: Request) -> dict:
    state = request.app.state
    checks = {}
    try:
        with state.session_factory() as db:
            db.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception:  # noqa: BLE001 - report, never raise from a health check
        checks["database"] = "unavailable"
    try:
        checks["redis"] = "ok" if state.redis.ping() else "unavailable"
    except Exception:  # noqa: BLE001
        checks["redis"] = "unavailable"
    ok = all(v == "ok" for v in checks.values())
    return {"status": "ok" if ok else "degraded", **checks, "models": state.ward.models_status, "version": request.app.version}
