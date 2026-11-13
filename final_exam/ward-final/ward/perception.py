"""Perception (cognitive function 1): turn raw CGM, activity, meal logs, text, photos and voice into features.

Stage contract:  perceive(raw: RawInput, replay: GlucoseReplay) -> PerceptionResult

Processing steps:
 1. validate timestamps and units, 2. detect missing / duplicated / implausible records,
 3. keep the original signal and add data-quality flags, 4. extract glucose features and
 rate of change, 5. recognise meal content (photo classifier), 6. convert speech to text,
 7. combine everything by time into one personal state vector.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
import pandas as pd

from . import config, lexicon

_trapz = getattr(np, "trapezoid", None) or np.trapz  # numpy >= 2 renamed trapz


# ----------------------------------------------------------------------------- glucose signal
def _runs(mask: pd.Series) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Start/end timestamps of consecutive True runs."""
    m = mask.fillna(False).astype(bool)
    if not m.any():
        return []
    grp = (m != m.shift()).cumsum()
    return [(seg.index[0], seg.index[-1]) for _, seg in m[m].groupby(grp[m])]


def _agree(a: pd.Series, b: pd.Series) -> pd.Series:
    """20/20 rule: sensors agree within 20 mg/dL below 100 mg/dL, otherwise within 20 %."""
    mean = (a + b) / 2
    diff = (a - b).abs()
    ok = np.where(mean < 100, diff <= 20, diff <= 0.2 * mean)
    return pd.Series(ok, index=a.index).where(a.notna() & b.notna())


def clean_glucose(raw: pd.DataFrame) -> pd.DataFrame:
    """Validate and resample both CGM sensors to a 5-minute grid with per-point flags.

    Dexcom G6 is the primary sensor. Libre Pro is cross-calibrated against it: the rolling
    24-hour median difference (past data only) is the sensor offset, so `libre_cal` is on
    the Dexcom scale. It fills Dexcom gaps and is used to cross-check readings.
    Only gaps <= 15 min are interpolated; longer gaps stay empty.
    """
    w = raw[["dexcom", "libre"]].copy()
    w = w[~w.index.duplicated(keep="first")]
    for c in ("dexcom", "libre"):
        w[c] = w[c].where(w[c].between(config.SENSOR_MIN, config.SENSOR_MAX))
    g = w.resample(config.RESAMPLE).mean()

    sig = pd.DataFrame(index=g.index)
    sig["dexcom"], sig["libre"] = g["dexcom"], g["libre"]
    paired = (sig["dexcom"] - sig["libre"]).rolling("24h", min_periods=12).median()
    last_pair = sig.index.to_series().where(sig["dexcom"].notna() & sig["libre"].notna()).ffill()
    sig["offset"] = paired.ffill()
    sig["calibration_age_h"] = (sig.index.to_series() - last_pair).dt.total_seconds() / 3600
    sig["libre_cal"] = sig["libre"] + sig["offset"].fillna(0)
    sig["glucose"] = sig["dexcom"]
    sig["source"] = np.where(sig["dexcom"].notna(), "dexcom", "missing")
    fallback = sig["dexcom"].isna() & sig["libre_cal"].notna()
    sig.loc[fallback, "glucose"] = sig.loc[fallback, "libre_cal"]
    sig.loc[fallback, "source"] = "libre"
    limit = config.MAX_INTERP_GAP_MIN // 5
    filled = sig["glucose"].interpolate(limit=limit, limit_area="inside")
    interp = sig["glucose"].isna() & filled.notna()
    sig["glucose"] = filled
    sig.loc[interp, "source"] = "interpolated"
    sig["agree"] = _agree(sig["dexcom"], sig["libre_cal"])
    sig["at_sensor_limit"] = sig[["dexcom", "libre"]].isin([config.SENSOR_MIN, config.SENSOR_MAX]).any(axis=1)
    sig["roc"] = sig["glucose"].diff(3) / 15.0  # mg/dL per minute over the last 15 min
    sig["roll_mean_30"] = sig["glucose"].rolling(6, min_periods=3).mean()
    return sig


def quality(sig: pd.DataFrame) -> dict:
    """Data-quality score in [0, 1] = completeness x (0.5 + 0.5 x sensor agreement)."""
    n = len(sig)
    if n == 0:
        return {"score": 0.0, "completeness": 0.0, "agreement": None, "flags": ["no data"]}
    src = sig["source"].value_counts()
    completeness = (src.get("dexcom", 0) + 0.5 * src.get("libre", 0)) / n
    agree = sig["agree"].dropna()
    agreement = float(agree.mean()) if len(agree) else 0.5
    flags = []
    if src.get("missing", 0):
        flags.append(f"{int(src['missing'])} readings missing (gap > {config.MAX_INTERP_GAP_MIN} min)")
    if src.get("libre", 0):
        flags.append(f"{int(src['libre'])} of {n} readings from the backup sensor (Dexcom offline)")
    if src.get("interpolated", 0):
        flags.append(f"{int(src['interpolated'])} short gaps interpolated")
    if len(agree) and agreement < 0.7:
        flags.append(f"calibrated sensors agree on only {agreement:.0%} of readings")
    if sig["at_sensor_limit"].any():
        flags.append("readings at sensor limit (40/400 mg/dL)")
    offset = sig["offset"].median()
    if pd.notna(offset):
        flags.append(f"Libre reads {offset:.0f} mg/dL below Dexcom (24-h offset, corrected)")
    if (sig["calibration_age_h"] > 24).any():
        flags.append("sensor calibration older than 24 h")
    score = completeness * (0.5 + 0.5 * agreement)
    return {
        "score": round(float(score), 2),
        "completeness": round(float(completeness), 2),
        "agreement": round(agreement, 2) if len(agree) else None,
        "sensor_offset": round(float(offset), 1) if pd.notna(offset) else None,
        "n_readings": n,
        "flags": flags,
    }


def trend_arrow(roc: float | None) -> str:
    if roc is None or np.isnan(roc):
        return "?"
    if roc >= 3: return "↑↑"
    if roc >= 2: return "↑"
    if roc >= 1: return "↗"
    if roc <= -3: return "↓↓"
    if roc <= -2: return "↓"
    if roc <= -1: return "↘"
    return "→"


def glucose_features(sig: pd.DataFrame, t) -> dict:
    s = sig["glucose"].loc[: pd.Timestamp(t)].dropna()
    if s.empty:
        return {"current": None}
    roc = sig["roc"].loc[: pd.Timestamp(t)].dropna()
    roc_now = float(roc.iloc[-1]) if len(roc) else np.nan
    return {
        "current": round(float(s.iloc[-1]), 1),
        "roc": round(roc_now, 2),
        "trend": trend_arrow(roc_now),
        "mean": round(float(s.mean()), 1),
        "cv_pct": round(float(s.std() / s.mean() * 100), 1),
        "tir_pct": round(float(s.between(config.TARGET_LOW, config.TARGET_HIGH).mean() * 100), 1),
        "tar_pct": round(float((s > config.TARGET_HIGH).mean() * 100), 1),
        "tbr_pct": round(float((s < config.TARGET_LOW).mean() * 100), 1),
    }


def meal_response(sig: pd.DataFrame, meal_time) -> dict:
    """Post-meal glucose response: baseline, peak, rise, time to peak and incremental AUC."""
    t0 = pd.Timestamp(meal_time)
    base = sig["glucose"].loc[t0 - pd.Timedelta(minutes=config.BASELINE_MIN): t0].median()
    post = sig["glucose"].loc[t0: t0 + pd.Timedelta(minutes=config.POSTMEAL_MIN)]
    if post.dropna().empty or np.isnan(base):
        return {"complete": False}
    peak_t = post.idxmax()
    excess = (post - base).clip(lower=0).fillna(0).to_numpy()
    return {
        "complete": bool(post.notna().mean() > 0.8),
        "baseline": round(float(base), 1),
        "peak": round(float(post.max()), 1),
        "delta": round(float(post.max() - base), 1),
        "time_to_peak_min": int((peak_t - t0).total_seconds() // 60),
        "iauc": round(float(_trapz(excess, dx=5) / 60), 1),  # mg/dL x h
        "glucose_2h": round(float(post.dropna().iloc[-1]), 1),
        "minutes_above_180": int((post > config.TARGET_HIGH).sum() * 5),
        "minutes_above_250": int((post > config.HIGH_L2).sum() * 5),
        "max_roc": round(float(sig["roc"].loc[t0: post.index[-1]].max()), 2),
    }


def signal_events(sig: pd.DataFrame) -> list[dict]:
    """Objective glucose episodes found in the window (scored later by Attention)."""
    events = []
    step = pd.Timedelta(config.RESAMPLE)
    long_enough = lambda a, b, m=config.LOW_MIN_DURATION: b - a + step >= pd.Timedelta(minutes=m)
    minutes = lambda a, b: int((b - a + step).total_seconds() // 60)
    low = config.TARGET_LOW
    floor = sig["libre"] <= config.SENSOR_MIN + 1
    # 1. low glucose on the primary sensor; the second sensor confirms it (raw value or at its 40 floor)
    for a, b in _runs((sig["dexcom"] < low)):
        if not long_enough(a, b):
            continue
        seg = sig.loc[a:b]
        confirmed = bool(((seg["libre"] < low) | floor.loc[a:b]).mean() >= 0.5)
        events.append({"type": "low_glucose", "start": a, "end": b, "minutes": minutes(a, b),
                       "min_dexcom": round(float(seg["dexcom"].min()), 1),
                       "min_libre_raw": round(float(seg["libre"].min()), 1),
                       "confirmed_by_second_sensor": confirmed})
    # 2. backup sensor reads low while the primary sensor is offline: cannot be verified
    for a, b in _runs(sig["dexcom"].isna() & (sig["libre"] < low)):
        if long_enough(a, b):
            seg = sig.loc[a:b]
            events.append({"type": "possible_low_single_sensor", "start": a, "end": b, "minutes": minutes(a, b),
                           "min_libre_raw": round(float(seg["libre"].min()), 1),
                           "min_libre_calibrated": round(float(seg["libre_cal"].min()), 1)})
    # 3. backup sensor reads low but the primary is in range
    for a, b in _runs((sig["libre"] < low) & (sig["dexcom"] >= low)):
        if not long_enough(a, b):
            continue
        seg = sig.loc[a:b]
        explained = bool((seg["libre_cal"] >= low).mean() >= 0.8)
        events.append({"type": "sensor_offset_low" if explained else "sensor_conflict",
                       "start": a, "end": b, "minutes": minutes(a, b),
                       "min_libre_raw": round(float(seg["libre"].min()), 1),
                       "min_libre_calibrated": round(float(seg["libre_cal"].min()), 1),
                       "median_dexcom": round(float(seg["dexcom"].median()), 1)})
    # 4. level-2 high glucose
    for a, b in _runs(sig["glucose"] > config.HIGH_L2):
        if long_enough(a, b, 30):
            events.append({"type": "high_glucose", "start": a, "end": b, "minutes": minutes(a, b),
                           "max": round(float(sig.loc[a:b, "glucose"].max()), 1)})
    # 5. primary sensor offline (backup used or nothing at all)
    for a, b in _runs(sig["dexcom"].isna()):
        if long_enough(a, b, 20):
            events.append({"type": "primary_sensor_offline", "start": a, "end": b, "minutes": minutes(a, b),
                           "backup_available": bool(sig.loc[a:b, "libre"].notna().mean() > 0.8)})
    return sorted(events, key=lambda e: e["start"])


# ----------------------------------------------------------------------------- activity and meals
def activity_features(raw: pd.DataFrame) -> dict:
    mets, hr = raw["mets"], raw["hr"]
    mean_mets = float(mets.mean()) if mets.notna().any() else np.nan
    active_min = int((mets >= config.ACTIVE_METS).sum())
    if np.isnan(mean_mets):
        level = "unknown"
    elif active_min >= 10:
        level = "active"
    elif mean_mets < config.SEDENTARY_METS:
        level = "sedentary"
    else:
        level = "light"
    return {
        "level": level,
        "mean_mets": round(mean_mets, 2) if not np.isnan(mean_mets) else None,
        "active_minutes": active_min,
        "mean_hr": round(float(hr.mean()), 1) if hr.notna().any() else None,
        "hr_missing_pct": round(float(hr.isna().mean() * 100), 1),
    }


def meal_record(row: pd.Series) -> dict:
    """Validate a logged meal. Implausible records are flagged, never silently fixed."""
    rec = {k: (None if pd.isna(row.get(k)) else row.get(k))
           for k in ("meal_type", "calories", "carbs", "protein", "fat", "fiber", "amount_pct", "image_path")}
    rec["time"] = row.name
    issues = []
    c, p, f, kcal = (rec[k] or 0 for k in ("carbs", "protein", "fat", "calories"))
    if max(c, p, f) > 300:
        issues.append("implausible macro value (> 300 g)")
    est = 4 * c + 4 * p + 9 * f
    if kcal and abs(est - kcal) > 100 and abs(est - kcal) / kcal > 0.5:
        issues.append(f"energy mismatch: macros imply {est:.0f} kcal, log says {kcal:.0f} kcal")
    if (rec["amount_pct"] or 0) > 100:
        issues.append(f"amount consumed {rec['amount_pct']:.0f}% (> 100%)")
    rec["issues"] = issues
    rec["plausible"] = not any(i.startswith(("implausible", "energy")) for i in issues)
    return rec


# ----------------------------------------------------------------------------- text (NLP)
_TOKEN = re.compile(r"[a-z]+(?:'[a-z]+)?")


def _singular(tok: str) -> str:
    if tok.endswith("ies") and len(tok) > 4:
        return tok[:-3] + "y"
    if tok.endswith("es") and tok[:-2].endswith(("ch", "sh", "x", "o")):
        return tok[:-2]
    if tok.endswith("s") and not tok.endswith("ss") and len(tok) > 3:
        return tok[:-1]
    return tok


def parse_text(text: str) -> dict:
    """Rule-based NLP: tokenise, normalise, match multi-word lexicon terms, detect negation."""
    if not text:
        return {"text": "", "tokens": [], "entities": [], "foods": [], "negated_foods": [],
                "symptoms": [], "activities": [], "barriers": []}
    low = text.lower().replace("’", "'")
    tokens = _TOKEN.findall(low)
    norm = [_singular(t) for t in tokens]
    tables = (("food", lexicon.FOOD_TERMS), ("symptom", lexicon.SYMPTOM_TERMS), ("activity", lexicon.ACTIVITY_TERMS))
    entities, used = [], set()
    for n in (3, 2, 1):                                   # longest match first
        for i in range(len(norm) - n + 1):
            if any(j in used for j in range(i, i + n)):
                continue
            for raw_form in (" ".join(tokens[i:i + n]), " ".join(norm[i:i + n])):
                hit = next(((kind, table[raw_form]) for kind, table in tables if raw_form in table), None)
                if hit:
                    kind, concept = hit
                    window = tokens[max(0, i - 3):i]
                    negated = any(w in lexicon.NEGATORS for w in window) and "but" not in window
                    entities.append({"text": " ".join(tokens[i:i + n]), "type": kind,
                                     "concept": concept, "negated": negated, "pos": i})
                    used.update(range(i, i + n))
                    break
    entities.sort(key=lambda e: e["pos"])
    barriers = sorted({v for k, v in lexicon.BARRIER_PHRASES.items() if k in low})
    pick = lambda kind, neg=False: sorted({e["concept"] for e in entities if e["type"] == kind and e["negated"] == neg})
    return {
        "text": text, "tokens": tokens, "entities": entities,
        "foods": pick("food"), "negated_foods": pick("food", True),
        "symptoms": pick("symptom"), "activities": pick("activity"), "barriers": barriers,
    }


# ----------------------------------------------------------------------------- photo and voice
def _quiet_transformers():
    """Silence model-loading progress bars and deprecation chatter in notebooks and the CLI."""
    import os
    os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    try:
        from transformers.utils import logging as hf_logging
        hf_logging.set_verbosity_error()
        hf_logging.disable_progress_bar()
    except Exception:  # older/newer transformers without these helpers: only cosmetic
        pass


@lru_cache(maxsize=1)
def _image_classifier():
    try:
        _quiet_transformers()
        from transformers import pipeline
        return pipeline("image-classification", model="nateraw/food")
    except Exception as exc:  # transformers/torch not installed or model download failed
        return exc


def recognize_meal_photo(path, top_k: int = 3) -> dict:
    """Food-101 ViT classifier (nateraw/food). Falls back gracefully if unavailable."""
    from PIL import Image, ImageOps
    clf = _image_classifier()
    if isinstance(clf, Exception):
        return {"available": False, "reason": f"image model unavailable: {type(clf).__name__}"}
    image = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    preds = clf(image, top_k=top_k)
    top = preds[0]
    return {
        "available": True, "model": "nateraw/food (ViT, Food-101)",
        "top_k": [(p["label"], round(float(p["score"]), 3)) for p in preds],
        "label": top["label"], "confidence": round(float(top["score"]), 3),
        "concept": lexicon.FOOD101_TO_CONCEPT.get(top["label"]),
        "confident": float(top["score"]) >= config.IMAGE_CONFIDENCE,
    }


@lru_cache(maxsize=1)
def _speech_model():
    try:
        _quiet_transformers()
        from transformers import pipeline
        return pipeline("automatic-speech-recognition", model="openai/whisper-tiny.en")
    except Exception as exc:
        return exc


def transcribe_voice(path, use_model: bool = True) -> dict:
    """Whisper tiny (English). Falls back to the sidecar transcript if the model is unavailable."""
    from pathlib import Path
    path = Path(path)
    asr = _speech_model() if use_model else RuntimeError("models disabled")
    if not isinstance(asr, Exception):
        try:
            import soundfile as sf
            audio, sr = sf.read(str(path))
            if audio.ndim > 1:
                audio = audio.mean(axis=1)
            text = asr({"raw": audio.astype("float32"), "sampling_rate": sr})["text"].strip()
            return {"text": text, "method": "openai/whisper-tiny.en", "seconds": round(len(audio) / sr, 1)}
        except Exception as exc:
            reason = type(exc).__name__
    else:
        reason = type(asr).__name__
    sidecar = path.with_suffix(".txt")
    text = sidecar.read_text(encoding="utf-8").strip() if sidecar.exists() else ""
    return {"text": text, "method": f"sidecar transcript (ASR unavailable: {reason})"}


def fuse_meal_foods(text_info: dict | None, voice_info: dict | None, photo: dict | None) -> dict:
    """Combine typed text, transcribed voice and the photo label into one list of foods."""
    reported, negated = set(), set()
    for info in (text_info, voice_info):
        if info:
            reported.update(info["foods"])
            negated.update(info["negated_foods"])
    foods = {f: ["user report"] for f in sorted(reported - negated)}
    note = None
    if photo and photo.get("available"):
        concept = photo.get("concept")
        if photo["confident"] and concept:
            if concept in negated:
                note = f"photo says {photo['label']} but the user excluded {concept} — user report kept"
            else:
                foods.setdefault(concept, []).append(f"photo {photo['confidence']:.2f}")
        elif concept and concept in foods:
            foods[concept].append(f"photo {photo['confidence']:.2f} (weak, agrees)")
        else:
            note = f"photo label '{photo['label']}' ({photo['confidence']:.2f}) below threshold — ignored"
    if foods and any("photo" in s for v in foods.values() for s in v) and reported:
        confidence = "high"
    elif foods:
        confidence = "medium"
    else:
        confidence = "low"
    return {"foods": foods, "excluded": sorted(negated), "confidence": confidence, "note": note}


# ----------------------------------------------------------------------------- full perception step
@dataclass
class RawInput:
    """Everything the user (or a prepared scenario) gives Ward for one cycle."""
    analysis_time: object
    meal_time: object = None
    text: str | None = None
    photo: str | None = None          # path (absolute, or relative to the data folder)
    voice: str | None = None
    sleep_hours: float | None = None
    scenario_id: str = "custom"
    title: str = "Own input"
    source: str = "scenario"          # scenario | logged meal | upload | catch-up

    def resolve(self, name: str | None):
        if not name:
            return None
        from pathlib import Path
        p = Path(name)
        return str(p if p.is_absolute() else config.DATA_DIR / p)


@dataclass
class PerceptionResult:
    t: pd.Timestamp
    window: tuple
    signal: pd.DataFrame
    quality: dict
    glucose: dict
    events: list
    activity: dict
    meal: dict | None = None
    text: dict | None = None
    voice: dict | None = None
    photo: dict | None = None
    history: pd.DataFrame = field(default_factory=pd.DataFrame)
    state: dict = field(default_factory=dict)
    raw: RawInput | None = None
    photo_path: str | None = None


def meal_history(sig: pd.DataFrame, raw: pd.DataFrame, meals: pd.DataFrame) -> pd.DataFrame:
    """Responses to all earlier meals: the personal pattern Attention compares against."""
    rows = []
    for t, row in meals.iterrows():
        rec, resp = meal_record(row), meal_response(sig, t)
        if not resp.get("complete"):
            continue
        act = activity_features(raw.loc[t: t + pd.Timedelta(minutes=config.POSTMEAL_MIN)])
        rows.append({"time": t, "meal_type": rec["meal_type"], "carbs": rec["carbs"], "protein": rec["protein"],
                     "fiber": rec["fiber"], "plausible": rec["plausible"], "delta": resp["delta"],
                     "fat": rec["fat"], "peak": resp["peak"], "iauc": resp["iauc"],
                     "time_to_peak_min": resp["time_to_peak_min"], "mean_mets": act["mean_mets"]})
    return pd.DataFrame(rows)


def perceive(raw: RawInput, replay, use_models: bool = True) -> PerceptionResult:
    """Stage entry point: parse, clean and extract features from one RawInput."""
    res = perceive_window(replay, raw.analysis_time, meal_time=raw.meal_time, text=raw.text,
                          photo_path=raw.resolve(raw.photo), voice_path=raw.resolve(raw.voice),
                          sleep_hours=raw.sleep_hours, use_models=use_models)
    res.raw, res.photo_path = raw, raw.photo
    return res


def perceive_window(replay, t, meal_time=None, text=None, photo_path=None, voice_path=None,
                    sleep_hours=None, lookback_hours: float = 3.0, use_models: bool = True) -> PerceptionResult:
    t = pd.Timestamp(t)
    raw_all = replay.until(t)
    sig_all = clean_glucose(raw_all)
    start = (pd.Timestamp(meal_time) - pd.Timedelta(minutes=60)) if meal_time else t - pd.Timedelta(hours=lookback_hours)
    sig = sig_all.loc[start:t]
    raw = raw_all.loc[start:t]

    meal = None
    if meal_time is not None:
        row = replay.meal_at(meal_time)
        meal = meal_record(row)
        meal["response"] = meal_response(sig_all, row.name)
        post_raw = raw_all.loc[row.name: row.name + pd.Timedelta(minutes=config.POSTMEAL_MIN)]
        meal["post_meal_activity"] = activity_features(post_raw)
    history = meal_history(sig_all, raw_all, replay.meals(until=(meal["time"] if meal else t) - pd.Timedelta(minutes=1)))

    text_info = parse_text(text) if text else None
    voice_info = None
    if voice_path:
        voice_info = transcribe_voice(voice_path, use_model=use_models)
        voice_info.update(parse_text(voice_info["text"]))
    photo = recognize_meal_photo(photo_path) if (photo_path and use_models) else None
    if meal is not None:
        meal["foods"] = fuse_meal_foods(text_info, voice_info, photo)

    q = quality(sig)
    gf = glucose_features(sig, t)
    act = meal["post_meal_activity"] if meal else activity_features(raw)
    reported_acts = set((text_info or {}).get("activities", [])) | set((voice_info or {}).get("activities", []))
    state = {
        "time": t,
        "glucose_now": gf.get("current"), "trend": gf.get("trend"), "roc": gf.get("roc"),
        "recent_meal": None if meal is None else {
            "type": meal["meal_type"], "carbs": meal["carbs"], "protein": meal["protein"],
            "fiber": meal["fiber"], "foods": sorted(meal["foods"]["foods"]),
            "rise": meal["response"].get("delta"), "peak": meal["response"].get("peak")},
        "activity_level": act["level"],
        "reported_activity": sorted(reported_acts),
        "sleep_hours": sleep_hours,
        "data_quality": q["score"],
    }
    return PerceptionResult(t=t, window=(start, t), signal=sig, quality=q, glucose=gf,
                            events=signal_events(sig), activity=act, meal=meal, text=text_info,
                            voice=voice_info, photo=photo, history=history, state=state)
