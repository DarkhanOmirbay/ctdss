"""Request and response models."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    role: Literal["patient", "clinician"]
    display_name: str
    patient_id: str | None = None


class FeedbackIn(BaseModel):
    response: Literal["accepted", "dismissed", "completed"]
    note: str | None = Field(default=None, max_length=500)


class FeedbackOut(BaseModel):
    recommendation_id: int
    status: str
    barriers: list[str]
    context: str


class RunSummary(BaseModel):
    id: int
    created_at: datetime
    scenario_id: str
    analysis_time: datetime
    decision: str
    action: str | None
    recommendation_id: int | None
    message: str
    status: str | None
    escalation_id: int | None


class RunDetail(BaseModel):
    id: int
    created_at: datetime
    escalation_id: int | None
    payload: dict


class EscalationSummary(BaseModel):
    id: int
    run_id: int
    patient_id: str
    reason: str
    status: str
    created_at: datetime
    reviewed_at: datetime | None
    analysis_time: datetime


class EscalationDetail(EscalationSummary):
    summary: dict
    message: str
    explanation: dict
    window: dict


class AuditEntry(BaseModel):
    id: int
    created_at: datetime
    username: str | None
    action: str
    target: str | None
    detail: dict | None


# --- Assignment 4: multi-criteria decision support -------------------------------------------------------------

class DecisionScenarioIn(BaseModel):
    """Decision context; the engine's eligibility contract validates the values."""
    id: str = Field(min_length=1, max_length=32)
    title: str = Field(min_length=1, max_length=200)
    status: str = Field(min_length=1, max_length=40)
    walking_feasible: bool
    alternative_available: bool
    meal_order_applicable: bool
    starch_present: bool
    sugary_drink_present: bool
    water_available: bool
    prohibited_actions: list[str] = Field(default_factory=list, max_length=10)
    max_time_min: float | None = Field(default=None, ge=0, le=10_000)


class DecisionAlternativeIn(BaseModel):
    alternative_id: str = Field(min_length=1, max_length=8)
    values: dict[str, float | None] = Field(max_length=10)  # criterion key → value (null = missing)


class DecisionIn(BaseModel):
    alternatives: list[DecisionAlternativeIn] = Field(min_length=1, max_length=10)
    weights: dict[str, float | None] = Field(max_length=10)
    scenario: DecisionScenarioIn


class WeightsIn(BaseModel):
    weights: dict[str, float | None] = Field(max_length=10)
