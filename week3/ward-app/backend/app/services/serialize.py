"""Turn an engine WardResult into a JSON payload for the web client."""
from __future__ import annotations

import json
import math
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from ward.knowledge import _fmt_path


def jsonable(obj):
    """Recursively convert pandas/numpy/datetime values into JSON-safe Python values."""
    if obj is None or isinstance(obj, (str, bool, int)):
        return obj
    if isinstance(obj, float):
        return None if math.isnan(obj) or math.isinf(obj) else obj
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return jsonable(float(obj))
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, (pd.Timestamp, datetime, date)):
        return pd.Timestamp(obj).isoformat()
    if isinstance(obj, pd.Timedelta):
        return obj.total_seconds()
    if isinstance(obj, Path):
        return obj.name
    if isinstance(obj, pd.DataFrame):
        return [jsonable(r) for r in obj.to_dict("records")]
    if isinstance(obj, pd.Series):
        return jsonable(obj.to_dict())
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted(jsonable(v) for v in obj)
    if obj is pd.NA or obj is pd.NaT:
        return None
    return str(obj)


# long-term memory keeps lists as JSON text; the API returns them as arrays
_JSON_TEXT_COLUMNS = ("foods", "rules", "barriers")


def stored_rows(table: pd.DataFrame) -> list[dict]:
    """Rows of a long-term memory table with its JSON text columns decoded."""
    rows = table.to_dict("records")
    for row in rows:
        for column in _JSON_TEXT_COLUMNS:
            if isinstance(row.get(column), str):
                row[column] = json.loads(row[column])
    return jsonable(rows)


def display_name(path_value: str | None) -> str | None:
    """Never expose server paths: keep only the dataset file name or a neutral label."""
    if not path_value:
        return None
    p = Path(str(path_value))
    if p.name.startswith(("photo-", "voice-")):
        return "uploaded photo" if p.name.startswith("photo-") else "recorded voice note"
    return p.name


def result_payload(result) -> dict:
    sc, p, a, m, k, o = (result.scenario, result.perception, result.attention, result.memory,
                         result.knowledge, result.output)
    meal = None
    if p.meal:
        meal = {key: p.meal.get(key) for key in ("time", "meal_type", "calories", "carbs", "protein", "fat", "fiber",
                                                 "amount_pct", "issues", "plausible")}
        meal.update(photo=display_name(p.meal.get("image_path")), response=p.meal.get("response"),
                    activity=p.meal.get("post_meal_activity"), foods=p.meal.get("foods"))
    facts = k["facts"]
    stm = dict(m["stm"])
    if stm.get("latest_input"):
        stm["latest_input"] = {key: (display_name(v) if key in ("photo", "voice") else v)
                               for key, v in stm["latest_input"].items()}
    payload = {
        "scenario": {"id": sc.get("id"), "title": sc.get("title"), "analysis_time": sc.get("analysis_time"),
                     "meal_time": sc.get("meal_time"), "text": sc.get("text"),
                     "photo": display_name(sc.get("photo")), "voice": display_name(sc.get("voice")),
                     "sleep_hours": sc.get("sleep_hours")},
        "trace": [{"step": s, "detail": d} for s, d in result.trace],
        "perception": {
            "window": {"start": p.window[0], "end": p.window[1]},
            "quality": p.quality, "glucose": p.glucose, "activity": p.activity, "meal": meal,
            "text": None if p.text is None else {key: p.text[key] for key in ("entities", "foods", "negated_foods",
                                                                                "symptoms", "activities", "barriers")},
            "voice": None if p.voice is None else {"text": p.voice.get("text"), "method": p.voice.get("method"),
                                                   "foods": p.voice.get("foods"), "activities": p.voice.get("activities")},
            "photo": p.photo,
            "events": p.events,
            "state": p.state,
        },
        "attention": {
            "ranking": [] if a.ranking.empty else a.ranking.drop(columns=["payload"]).to_dict("records"),
            "focus": None if a.focus is None else {key: a.focus[key] for key in ("item", "category", "score",
                                                                                  "confidence", "gate", "reasons")},
            "meal_score": a.meal_score,
        },
        "memory": {"working": stm, "retrieved": m["retrieved"], "written": m["written"]},
        "knowledge": {
            "fired": k["fired"],
            "ranking": [] if k["ranking"].empty else k["ranking"].to_dict("records"),
            "state": facts.get("state"),
            "contributors": [_fmt_path(path) for path in facts.get("contributors", {}).values()],
            "evidence": facts.get("evidence"),
            "barriers": facts.get("barriers", []),
        },
        "output": o,
    }
    return jsonable(payload)
