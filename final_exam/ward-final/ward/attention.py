"""Attention (cognitive function 2): decide which perceived items matter for the current decision.

Stage contract:  attend(perception: PerceptionResult) -> AttentionResult

Every candidate gets an importance score in [0, 1] built from named criteria, plus a
confidence value. Safety items (confirmed lows, symptoms) always rank first; items
explained as sensor noise are filtered out; low-confidence items are routed to a
"needs confirmation" path instead of an autonomous decision.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from . import config

# weights of the post-meal importance score (sum = 1)
MEAL_WEIGHTS = {
    "rise": 0.30,        # peak minus pre-meal baseline
    "peak": 0.20,        # how far the peak went above 140 mg/dL
    "time_high": 0.15,   # minutes above 180 mg/dL in the 2 h after the meal
    "speed": 0.10,       # fastest rate of rise
    "personal": 0.15,    # deviation from this person's usual response to the same meal type
    "sedentary": 0.10,   # no activity after the meal (a modifiable factor)
}

EVENT_SCORES = {  # fixed priorities for non-meal items (predefined safety priority)
    "low_glucose": 1.00,
    "symptom": 0.90,
    "possible_low_single_sensor": 0.75,
    "high_glucose": 0.70,
    "sensor_conflict": 0.60,
    "implausible_meal_log": 0.50,
    "primary_sensor_offline": 0.45,
    "uncertain_photo": 0.25,
    "sensor_offset_low": 0.10,
}

clip = lambda x: float(np.clip(x, 0.0, 1.0))


def personal_pattern(history: pd.DataFrame, meal_type: str, delta: float) -> dict:
    """Robust z-score of this rise against earlier meals of the same type."""
    same = history[(history["meal_type"] == meal_type) & history["plausible"]] if len(history) else history
    if len(same) < 3:
        return {"n": len(same), "median_rise": None, "z": 0.0}
    med = float(same["delta"].median())
    mad = float((same["delta"] - med).abs().median()) * 1.4826 or 1.0
    return {"n": len(same), "median_rise": round(med, 1), "z": round((delta - med) / mad, 2)}


def anomaly_scores(history: pd.DataFrame, current: dict | None) -> pd.DataFrame:
    """IsolationForest over the persona's meal responses (carbs, rise, peak, iAUC, timing, activity)."""
    cols = ["carbs", "delta", "peak", "iauc", "time_to_peak_min", "mean_mets"]
    h = history[history["plausible"]].dropna(subset=cols).copy() if len(history) else history
    if current is not None:
        h = pd.concat([h, pd.DataFrame([current])], ignore_index=True)
    if len(h) < 8:
        return pd.DataFrame()
    model = IsolationForest(n_estimators=200, contamination=0.15, random_state=0).fit(h[cols])
    h["anomaly_score"] = (-model.decision_function(h[cols])).round(3)
    h["is_anomaly"] = model.predict(h[cols]) == -1
    return h


def score_meal(meal: dict, history: pd.DataFrame) -> dict:
    r, act = meal["response"], meal["post_meal_activity"]
    pp = personal_pattern(history, meal["meal_type"], r["delta"])
    parts = {
        "rise": clip(r["delta"] / 100),
        "peak": clip((r["peak"] - 140) / 110),
        "time_high": clip(r["minutes_above_180"] / 120),
        "speed": clip((r["max_roc"] or 0) / 4),
        "personal": clip(pp["z"] / 2),
        "sedentary": {"sedentary": 1.0, "light": 0.5}.get(act["level"], 0.0),
    }
    contrib = {k: round(MEAL_WEIGHTS[k] * v, 3) for k, v in parts.items()}
    text = {
        "rise": f"rise {r['delta']:+.0f} mg/dL (spike threshold {config.SPIKE_DELTA})",
        "peak": f"peak {r['peak']:.0f} mg/dL (target < {config.TARGET_HIGH})",
        "time_high": f"{r['minutes_above_180']} min above {config.TARGET_HIGH} mg/dL",
        "speed": f"fastest rise {r['max_roc']:.1f} mg/dL/min",
        "personal": (f"usual {meal['meal_type']} rise {pp['median_rise']:+.0f} mg/dL (z = {pp['z']:+.1f})"
                     if pp["median_rise"] is not None else "not enough history yet"),
        "sedentary": f"activity after meal: {act['level']} (mean {act['mean_mets']} METs)",
    }
    reasons = [f"{text[k]} → +{contrib[k]:.2f}" for k in MEAL_WEIGHTS]
    return {"score": round(sum(contrib.values()), 2), "parts": contrib, "reasons": reasons, "personal": pp}


@dataclass
class AttentionResult:
    ranking: pd.DataFrame
    focus: dict | None
    selected: list = field(default_factory=list)
    filtered: list = field(default_factory=list)
    meal_score: dict | None = None
    anomalies: pd.DataFrame = field(default_factory=pd.DataFrame)
    perception: object = None          # upstream PerceptionResult (input of this stage)
    threshold: float = config.SELECT_THRESHOLD


def attend(perc, select_threshold: float = config.SELECT_THRESHOLD) -> AttentionResult:
    q = perc.quality["score"]
    items = []

    def add(item, category, score, confidence, reasons, payload=None):
        items.append({"item": item, "category": category, "score": round(score, 2),
                      "confidence": round(confidence, 2), "reasons": reasons, "payload": payload or {}})

    meal_score, anomalies = None, pd.DataFrame()
    if perc.meal is not None and perc.meal["response"].get("complete"):
        m = perc.meal
        meal_score = score_meal(m, perc.history)
        cur = {"time": m["time"], "meal_type": m["meal_type"], "carbs": m["carbs"], "protein": m["protein"],
               "fiber": m["fiber"], "plausible": m["plausible"], "delta": m["response"]["delta"],
               "peak": m["response"]["peak"], "iauc": m["response"]["iauc"],
               "time_to_peak_min": m["response"]["time_to_peak_min"],
               "mean_mets": m["post_meal_activity"]["mean_mets"]}
        anomalies = anomaly_scores(perc.history, cur)
        reasons = list(meal_score["reasons"])
        if len(anomalies) and bool(anomalies.iloc[-1]["is_anomaly"]):
            reasons.append(f"IsolationForest: unusual response for this person (score {anomalies.iloc[-1]['anomaly_score']:.2f})")
        add(f"{m['meal_type']} response", "post-meal response", meal_score["score"], q, reasons,
            {"delta": m["response"]["delta"], "peak": m["response"]["peak"]})
        if not m["plausible"]:
            add("meal log", "data quality", EVENT_SCORES["implausible_meal_log"], 1.0, m["issues"])
        foods = m.get("foods", {})
        if perc.photo and perc.photo.get("available") and not perc.photo["confident"]:
            add(f"photo label '{perc.photo['label']}'", "perception confidence", EVENT_SCORES["uncertain_photo"],
                perc.photo["confidence"], [foods.get("note") or "photo label below confidence threshold; user report used"])

    for ev in perc.events:
        t = ev["type"]
        span = f"{ev['start']:%H:%M}–{(ev['end'] + pd.Timedelta(config.RESAMPLE)):%H:%M}"
        if t == "low_glucose":
            conf = 0.95 if ev["confirmed_by_second_sensor"] else 0.5
            add(f"low glucose {span}", "safety", EVENT_SCORES[t], conf,
                [f"Dexcom below {config.TARGET_LOW} mg/dL for {ev['minutes']} min (min {ev['min_dexcom']:.0f})",
                 "confirmed by Libre" if ev["confirmed_by_second_sensor"] else "NOT confirmed by Libre"], ev)
        elif t == "possible_low_single_sensor":
            add(f"backup sensor low {span}", "data quality", EVENT_SCORES[t], 0.3,
                [f"only the backup Libre is running: raw {ev['min_libre_raw']:.0f} mg/dL, "
                 f"calibrated {ev['min_libre_calibrated']:.0f} mg/dL", "primary sensor offline — cannot be verified"], ev)
        elif t == "sensor_offset_low":
            add(f"Libre-only low {span}", "filtered (sensor offset)", EVENT_SCORES[t], 0.9,
                [f"Libre raw {ev['min_libre_raw']:.0f} mg/dL but Dexcom {ev['median_dexcom']:.0f} mg/dL",
                 f"after offset correction Libre = {ev['min_libre_calibrated']:.0f} mg/dL → not a real low"], ev)
        elif t == "sensor_conflict":
            add(f"sensor conflict {span}", "data quality", EVENT_SCORES[t], 0.4,
                [f"calibrated Libre {ev['min_libre_calibrated']:.0f} vs Dexcom {ev['median_dexcom']:.0f} mg/dL"], ev)
        elif t == "high_glucose":
            add(f"high glucose {span}", "safety", EVENT_SCORES[t] + clip(ev["minutes"] / 600) * 0.2, q,
                [f"above {config.HIGH_L2} mg/dL for {ev['minutes']} min (max {ev['max']:.0f})"], ev)
        elif t == "primary_sensor_offline":
            add(f"Dexcom offline {span}", "data quality", EVENT_SCORES[t], 1.0,
                [f"no primary-sensor data for {ev['minutes']} min",
                 "backup Libre available" if ev["backup_available"] else "no backup data"], ev)

    symptoms = sorted(set((perc.text or {}).get("symptoms", [])) | set((perc.voice or {}).get("symptoms", [])))
    if symptoms:
        add("reported symptoms", "safety", EVENT_SCORES["symptom"], 0.8,
            [f"user reports: {', '.join(symptoms)}"], {"symptoms": symptoms})

    ranking = pd.DataFrame(items)
    if ranking.empty:
        return AttentionResult(ranking=ranking, focus=None, anomalies=anomalies, perception=perc,
                               threshold=select_threshold)
    ranking = ranking.sort_values(["score", "confidence"], ascending=False).reset_index(drop=True)
    ranking.insert(0, "rank", range(1, len(ranking) + 1))
    ranking["selected"] = ranking["score"] >= select_threshold
    ranking["gate"] = np.where(~ranking["selected"], "ignored",
                               np.where(ranking["confidence"] < config.QUALITY_THRESHOLD, "needs confirmation", "pass"))
    selected = ranking[ranking["selected"]].to_dict("records")
    filtered = ranking[~ranking["selected"]].to_dict("records")
    focus = selected[0] if selected else None  # nothing important → no focus item
    return AttentionResult(ranking=ranking, focus=focus, selected=selected, filtered=filtered,
                           meal_score=meal_score, anomalies=anomalies, perception=perc, threshold=select_threshold)
