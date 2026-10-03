"""Read-only data: persona, demo scenarios, logged meals, the replayed glucose stream and meal photos."""
from __future__ import annotations

from datetime import datetime

import pandas as pd
from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import FileResponse

from ..deps import CurrentUser, WardDep

router = APIRouter(tags=["data"])


@router.get("/persona")
def persona(user: CurrentUser, ward: WardDep) -> dict:
    return ward.persona_view()


@router.get("/scenarios")
def scenarios(user: CurrentUser, ward: WardDep) -> list[dict]:
    return ward.scenario_list()


@router.get("/meals")
def meals(user: CurrentUser, ward: WardDep) -> list[dict]:
    return ward.meal_list()


@router.get("/glucose")
def glucose(user: CurrentUser, ward: WardDep, end: datetime | None = None,
            hours: float = Query(default=6, ge=1, le=24)) -> dict:
    """Replay window ending at `end` (only data recorded up to that moment, like a live feed)."""
    return ward.glucose_window(pd.Timestamp(end) if end else None, hours)


@router.get("/photos/{name}")
def photo(name: str, user: CurrentUser, ward: WardDep) -> FileResponse:
    path = ward.photo_file(name)
    if path is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo not found.")
    return FileResponse(path, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=86400"})
