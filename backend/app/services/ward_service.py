"""Bridge between the web API and the Ward cognitive engine (../engine/ward)."""
from __future__ import annotations

import io
import logging
import re
import shutil
import threading
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sqlalchemy.engine import Engine  # noqa: E402
from ward import config as ward_config  # noqa: E402
from ward import perception, viz  # noqa: E402
from ward.data import GlucoseReplay, load_cgmacros, load_persona  # noqa: E402
from ward.knowledge import KnowledgeBase  # noqa: E402
from ward.memory import LongTermMemory  # noqa: E402
from ward.pipeline import WardPipeline, load_scenarios, record_feedback  # noqa: E402

from ..core.config import Settings  # noqa: E402
from .serialize import display_name, jsonable, result_payload, stored_rows  # noqa: E402
from .working_memory import WorkingMemoryStore  # noqa: E402

log = logging.getLogger("ward.service")
PHOTO_NAME = re.compile(r"^\d{8}-PHOTO-[\d-]+\.jpg$")
MAX_ANALYSIS_LAG = pd.Timedelta(hours=6)


class WardInputError(ValueError):
    """The analysis request cannot be served; the message is safe to show to the user."""


@dataclass
class RunInput:
    scenario_id: str | None = None
    analysis_time: pd.Timestamp | None = None
    meal_time: pd.Timestamp | None = None
    text: str | None = None
    sleep_hours: float | None = None
    consent_media: bool = False
    use_scenario_media: bool = True


@dataclass
class RunOutcome:
    scenario_id: str
    analysis_time: pd.Timestamp
    payload: dict
    highlight: dict
    clinician_pdf: bytes | None


class WardService:
    def __init__(self, settings: Settings, db_engine: Engine, working_memory: WorkingMemoryStore):
        self.settings = settings
        self.replay = GlucoseReplay(load_cgmacros())
        self.persona = load_persona()
        self.scenarios = {s["id"]: s for s in load_scenarios()}
        self.kb = KnowledgeBase()
        self.ltm = LongTermMemory(engine=db_engine)
        self.working_memory = working_memory
        self.models_status = "disabled" if not settings.use_models else "not loaded"
        self._lock = threading.Lock()  # the engine (knowledge graph, matplotlib) is not thread-safe
        self._photos_dir = ward_config.CGM_DIR / "photos"
        self._window_cache: dict = {}

    @property
    def patient_id(self) -> str:
        return self.persona.user_id

    # ------------------------------------------------------------------ models
    def warm_models(self) -> None:
        """Download/load the photo and speech models in the background so the first request is fast."""
        self.models_status = "loading"
        failed = [name for name, model in (("photo", perception._image_classifier()),
                                           ("voice", perception._speech_model())) if isinstance(model, Exception)]
        self.models_status = "ready" if not failed else "unavailable: " + ", ".join(failed)
        log.info("models: %s", self.models_status)

    # ------------------------------------------------------------------ read-only views
    def persona_view(self) -> dict:
        return jsonable({**self.persona.to_dict(), "recording": {"start": self.replay.start, "end": self.replay.end}})

    def scenario_list(self) -> list[dict]:
        # scenarios.json is hand-written ("2022-04-07 12:36"); the API returns ISO 8601 like /meals,
        # so the client can match a scenario's meal against the meal list
        def ts(value):
            return pd.Timestamp(value) if value else None

        return jsonable([{**{k: s.get(k) for k in ("id", "title", "text", "sleep_hours")},
                          "analysis_time": ts(s.get("analysis_time")), "meal_time": ts(s.get("meal_time")),
                          "photo": display_name(s.get("photo")), "voice": bool(s.get("voice")),
                          "suggested_feedback": s.get("feedback")} for s in self.scenarios.values()])

    def meal_list(self) -> list[dict]:
        rows = []
        for t, m in self.replay.meals().iterrows():
            rows.append({"time": t, "meal_type": m["meal_type"], "calories": m["calories"], "carbs": m["carbs"],
                         "protein": m["protein"], "fat": m["fat"], "fiber": m["fiber"],
                         "photo": display_name(m["image_path"]) if isinstance(m["image_path"], str) else None})
        return jsonable(rows)

    def glucose_window(self, end: pd.Timestamp | None, hours: float) -> dict:
        """5-minute signal, meals and detected episodes for the chart (data up to `end` only)."""
        end = self._clamp(end or self.replay.end).floor("5min")
        key = (end, float(hours))
        if key not in self._window_cache:
            if len(self._window_cache) > 128:
                self._window_cache.clear()
            start = end - pd.Timedelta(hours=hours)
            sig = perception.clean_glucose(self.replay.until(end)).loc[start:end]
            points = [{"t": t, "dexcom": r.dexcom, "libre": r.libre, "libre_cal": r.libre_cal,
                       "glucose": r.glucose, "source": r.source} for t, r in sig.iterrows()]
            meals = [{"t": t, "meal_type": m["meal_type"], "carbs": m["carbs"],
                      "photo": display_name(m["image_path"]) if isinstance(m["image_path"], str) else None}
                     for t, m in self.replay.meals().loc[start:end].iterrows()]
            self._window_cache[key] = jsonable({
                "start": start, "end": end, "points": points, "meals": meals,
                "events": perception.signal_events(sig),
                "target": [ward_config.TARGET_LOW, ward_config.TARGET_HIGH]})
        return self._window_cache[key]

    def photo_file(self, name: str) -> Path | None:
        if not PHOTO_NAME.fullmatch(name):
            return None
        path = (self._photos_dir / name).resolve()
        return path if path.parent == self._photos_dir.resolve() and path.is_file() else None

    def scenario_media(self, rel: str | None) -> Path | None:
        return (ward_config.DATA_DIR / rel) if rel else None

    # ------------------------------------------------------------------ cognitive cycle
    def run(self, req: RunInput, photo_path: Path | None = None, voice_path: Path | None = None) -> RunOutcome:
        sc_def = None
        if req.scenario_id:
            sc_def = self.scenarios.get(req.scenario_id)
            if sc_def is None:
                raise WardInputError(f"Unknown scenario '{req.scenario_id}'.")
        analysis_time = req.analysis_time or (pd.Timestamp(sc_def["analysis_time"]) if sc_def else None)
        if analysis_time is None:
            raise WardInputError("Choose a time to analyse.")
        analysis_time = pd.Timestamp(analysis_time)
        if not (self.replay.start + pd.Timedelta(hours=1) <= analysis_time <= self.replay.end):
            raise WardInputError(f"The time must be inside the recording ({self.replay.start:%d %b} – {self.replay.end:%d %b %Y}).")

        meal_time = req.meal_time if req.meal_time is not None else (
            pd.Timestamp(sc_def["meal_time"]) if sc_def and sc_def.get("meal_time") else None)
        meal_row = None
        if meal_time is not None:
            try:
                meal_row = self.replay.meal_at(meal_time)
            except KeyError as exc:
                raise WardInputError("No meal was logged at that time.") from exc
            if not (meal_row.name <= analysis_time <= meal_row.name + MAX_ANALYSIS_LAG):
                raise WardInputError("Analyse a meal between its start and six hours later.")

        text = req.text if req.text is not None else (sc_def.get("text") if sc_def else None)
        text = (text or "").strip() or None
        photo = str(photo_path) if photo_path else None
        voice = str(voice_path) if voice_path else None
        if req.use_scenario_media:
            if photo is None and sc_def and sc_def.get("photo"):
                photo = sc_def["photo"]
            elif photo is None and meal_row is not None and isinstance(meal_row["image_path"], str):
                photo = f"cgmacros/{meal_row['image_path']}"
            if voice is None and sc_def and sc_def.get("voice"):
                voice = sc_def["voice"]
        sleep = req.sleep_hours if req.sleep_hours is not None else (sc_def.get("sleep_hours") if sc_def else None)

        sc = {"id": req.scenario_id or "live", "title": sc_def["title"] if sc_def else "Live analysis",
              "analysis_time": str(analysis_time), "meal_time": str(meal_row.name) if meal_row is not None else None,
              "text": text, "photo": photo, "voice": voice, "sleep_hours": sleep}

        pid = self.patient_id
        with self._lock:
            stm = self.working_memory.load(pid)
            pipeline = WardPipeline(self.replay, self.persona, self.ltm, stm=stm, kb=self.kb,
                                    use_models=self.settings.use_models, consent_media=req.consent_media)
            result = pipeline.run(sc)
            if stm.latest_input:
                stm.latest_input = {k: (display_name(v) if k in ("photo", "voice") else v)
                                    for k, v in stm.latest_input.items()}
            self.working_memory.save(pid, stm)
            nodes, edges, foods = viz.highlight_for(result, self.kb)
            pdf = None
            if result.output["clinician_summary"]:
                buf = io.BytesIO()
                viz.export_clinician_pdf(result, buf)
                pdf = buf.getvalue()
            payload = result_payload(result)
        highlight = {"nodes": sorted(nodes), "edges": sorted([list(e) for e in edges]), "foods": list(foods)}
        return RunOutcome(scenario_id=sc["id"], analysis_time=analysis_time, payload=payload,
                          highlight=highlight, clinician_pdf=pdf)

    def feedback(self, recommendation_id: int, meal_type: str | None, response: str, note: str | None) -> dict:
        return record_feedback(self.ltm, self.patient_id, recommendation_id, meal_type, response, note)

    # ------------------------------------------------------------------ memory
    def memory_view(self) -> dict:
        pid = self.patient_id
        stm = self.working_memory.load(pid)
        meals = self.ltm.table("meal_events", limit=12, user_id=pid).drop(columns=["photo_path", "user_id"])
        return jsonable({
            "working": {**stm.snapshot(), "expires_in_seconds": self.working_memory.seconds_left(pid)},
            "long_term": {
                "counts": self.ltm.counts(pid),
                "preferences": self.ltm.preferences(pid),
                "action_feedback": self.ltm.action_feedback(pid),
                "meals": stored_rows(meals),
                "recommendations": stored_rows(
                    self.ltm.table("recommendations", limit=10, user_id=pid).drop(columns=["user_id"])),
                "feedback": stored_rows(self.ltm.table("feedback", limit=10, user_id=pid).drop(columns=["user_id"])),
            },
        })

    def forget(self, uploads_dir: Path) -> None:
        """Right to be forgotten: long-term memory, working memory and stored photos of the patient."""
        pid = self.patient_id
        with self._lock:
            self.ltm.reset(pid)
            self.working_memory.clear(pid)
        shutil.rmtree(uploads_dir / pid, ignore_errors=True)

    def graph_png(self, highlight: dict) -> bytes:
        with self._lock:
            g = viz.knowledge_subgraph(self.kb, highlight.get("foods") or ["burrito", "salad"])
            fig, ax = plt.subplots(figsize=(14, 8.5))
            viz.draw_knowledge_graph(g, set(highlight.get("nodes", [])), {tuple(e) for e in highlight.get("edges", [])}, ax=ax)
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
            plt.close(fig)
        return buf.getvalue()

    def _clamp(self, t) -> pd.Timestamp:
        t = pd.Timestamp(t)
        return min(max(t, self.replay.start + pd.Timedelta(hours=1)), self.replay.end)
