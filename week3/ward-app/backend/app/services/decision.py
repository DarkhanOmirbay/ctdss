"""Assignment 4 inside the web app: the engine's WSM/TOPSIS model behind a JSON API."""
from __future__ import annotations

import json
from functools import cache

import pandas as pd
from ward.knowledge import KnowledgeBase
from ward.mcdm import (PRESETS, POLICY_VERSION, REQUIREMENTS, STATUSES, ValidationError, export_csv, export_json,
                       load_demo_data, normalize_weights, run_analysis, scenario_from_ward, validate_inputs)

from ..schemas import DecisionIn

ELIGIBILITY_FIELDS = {field: reason for reqs in REQUIREMENTS.values() for field, reason in reqs}


@cache
def _data() -> tuple[pd.DataFrame, list[dict], list[dict]]:
    return load_demo_data()


def setup() -> dict:
    """Everything the Decision Lab needs to start: matrix, criteria, scenarios, presets and policy."""
    frame, criteria, scenarios = _data()
    return {
        "policy_version": POLICY_VERSION,
        "alternatives": frame.to_dict("records"),
        "criteria": criteria,
        "scenarios": scenarios,
        "presets": {name: dict(zip([c["key"] for c in criteria], w)) for name, w in PRESETS.items()},
        "statuses": list(STATUSES),
        "eligibility_fields": ELIGIBILITY_FIELDS,
    }


def _frame(body: DecisionIn) -> pd.DataFrame:
    """Matrix from the request; IDs, actions and labels always come from the server's fixtures."""
    frame, criteria, _ = _data()
    known = frame.set_index("alternative_id")
    ids = [a.alternative_id for a in body.alternatives]
    if sorted(ids) != sorted(known.index) or len(set(ids)) != len(ids):
        raise ValidationError([f"Send values for exactly these alternatives: {', '.join(known.index)}."])
    keys = [c["key"] for c in criteria]
    rows = []
    for a in body.alternatives:
        if set(a.values) != set(keys):
            raise ValidationError([f"{a.alternative_id}: send a value for every criterion ({', '.join(keys)})."])
        rows.append({"alternative_id": a.alternative_id, "action_id": known.loc[a.alternative_id, "action_id"],
                     "label": known.loc[a.alternative_id, "label"], **a.values})
    return pd.DataFrame(rows)


def _bundle(body: DecisionIn) -> dict:
    _, criteria, _ = _data()
    inputs = validate_inputs(_frame(body), criteria, body.weights)
    return run_analysis(inputs, body.scenario.model_dump())


def analyze(body: DecisionIn) -> dict:
    """Full-precision result with every intermediate matrix — the same content as the JSON download."""
    return json.loads(export_json(_bundle(body)))


def export(body: DecisionIn, fmt: str) -> str:
    bundle = _bundle(body)
    return export_csv(bundle) if fmt == "csv" else export_json(bundle)


def normalized(weights: dict) -> dict:
    return normalize_weights(weights)


def context_from_run(payload: dict, decision: str, preferences: dict, kb: KnowledgeBase, title: str) -> dict:
    meal = (payload.get("perception") or {}).get("meal") or {}
    fused = meal.get("foods") or {}
    return scenario_from_ward(decision, sorted((fused.get("foods") or {}).keys()), fused.get("excluded") or [],
                              preferences, kb, title=title)
