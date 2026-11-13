"""Memory (cognitive function 3): short-term (current session) and long-term (SQLite, survives restarts).

Stage contract:  remember(attention: AttentionResult, store: MemoryStore) -> MemoryResult

Short-term (working) memory keeps the latest readings, input, selected items, intermediate results and the
current recommendation. Long-term memory keeps the profile, every perceived meal response, delivered
recommendations, human decisions, feedback, learned preferences and the parameters written by Learning.
What is retrieved here changes later results: stored meals become personal evidence and training data,
barriers become constraints, feedback history and learned parameters change the ranking.

SQLAlchemy Core keeps the same code usable on SQLite (this app) and PostgreSQL.
"""
from __future__ import annotations

import json
import re
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sqlalchemy import (Boolean, Column, DateTime, Float, ForeignKey, Integer, MetaData, String, Table, Text,
                        UniqueConstraint, create_engine, delete, func, select, text, update)
from sqlalchemy.engine import Engine

from . import config

# ----------------------------------------------------------------------------- privacy
SENSITIVE_WITHOUT_CONSENT = {
    "raw meal photos": "can show the user's home, family or location",
    "voice recordings": "biometric data that identifies the speaker",
    "free-text notes": "may contain names, contacts or other health details",
    "exact location / workplace": "not needed for coaching",
}
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_PHONE = re.compile(r"\+?\d[\d\s().-]{7,}\d")


def redact(text: str | None) -> str | None:
    """Protection measure: strip e-mail addresses and phone numbers before storage."""
    if not text:
        return text
    return _PHONE.sub("[phone]", _EMAIL.sub("[email]", text))


# ----------------------------------------------------------------------------- short-term memory
class ShortTermMemory:
    """Working memory of the current session; cleared when the program stops (or its TTL expires)."""

    def __init__(self, maxlen: int = config.STM_READINGS):
        self.readings: deque = deque(maxlen=maxlen)
        self.latest_input: dict | None = None
        self.actions: list[dict] = []
        self.selected: list[dict] = []
        self.intermediate: dict = {}
        self.recommendation: dict | None = None

    def observe(self, signal: pd.DataFrame) -> None:
        for ts, g in signal["glucose"].dropna().items():
            self.readings.append((ts, round(float(g), 1)))

    def log(self, step: str, detail: str) -> None:
        self.actions.append({"step": step, "detail": detail})
        del self.actions[:-50]  # keep the session log bounded

    def snapshot(self) -> dict:
        r = list(self.readings)
        return {
            "readings_kept": f"{len(r)} (max {self.readings.maxlen})",
            "window": f"{r[0][0]:%m-%d %H:%M} → {r[-1][0]:%m-%d %H:%M}" if r else None,
            "latest_input": self.latest_input,
            "selected_items": [s["item"] for s in self.selected],
            "intermediate": self.intermediate,
            "recommendation": self.recommendation,
            "action_history": [f"{a['step']}: {a['detail']}" for a in self.actions[-6:]],
        }

    def clear(self) -> None:
        self.__init__(self.readings.maxlen)

    # -- serialisation (the web API keeps working memory in Redis between requests)
    def to_dict(self) -> dict:
        keep = ("item", "category", "score", "confidence", "gate")
        return {
            "maxlen": self.readings.maxlen,
            "readings": [(pd.Timestamp(ts).isoformat(), g) for ts, g in self.readings],
            "latest_input": self.latest_input,
            "actions": self.actions,
            "selected": [{k: s.get(k) for k in keep} for s in self.selected],
            "intermediate": self.intermediate,
            "recommendation": self.recommendation,
        }

    @classmethod
    def from_dict(cls, data: dict | None) -> "ShortTermMemory":
        stm = cls(int((data or {}).get("maxlen") or config.STM_READINGS))
        if not data:
            return stm
        stm.readings.extend((pd.Timestamp(ts), g) for ts, g in data.get("readings", []))
        stm.latest_input = data.get("latest_input")
        stm.actions = list(data.get("actions", []))
        stm.selected = list(data.get("selected", []))
        stm.intermediate = dict(data.get("intermediate") or {})
        stm.recommendation = data.get("recommendation")
        return stm


# ----------------------------------------------------------------------------- long-term memory schema
metadata = MetaData()

profile = Table(
    "profile", metadata,
    Column("user_id", String(64), primary_key=True),
    Column("data", Text, nullable=False),
    Column("consent_media", Boolean, nullable=False, default=False),
    Column("updated_at", DateTime(timezone=True)),
)
meal_events = Table(
    "meal_events", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", String(64), nullable=False, index=True),
    Column("meal_time", DateTime, nullable=False),
    Column("meal_type", String(16)),
    Column("carbs", Float), Column("protein", Float), Column("fiber", Float),
    Column("foods", Text),
    Column("mean_mets", Float),
    Column("rise", Float), Column("peak", Float),
    Column("activity", String(16)),
    Column("importance", Float),
    Column("photo_path", Text),
    Column("source", String(32)),
    UniqueConstraint("user_id", "meal_time", name="uq_meal_events_user_time"),
)
recommendations = Table(
    "recommendations", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", String(64), nullable=False, index=True),
    Column("created_at", DateTime(timezone=True)),
    Column("scenario", String(32)),
    Column("decision", String(64)),
    Column("action", String(64)),
    Column("message", Text),
    Column("rules", Text),
    Column("status", String(16), nullable=False, default="delivered"),
)
feedback = Table(
    "feedback", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("recommendation_id", Integer, ForeignKey("recommendations.id", ondelete="CASCADE")),
    Column("user_id", String(64), index=True),
    Column("created_at", DateTime(timezone=True)),
    Column("response", String(16)),
    Column("note", Text),
    Column("barriers", Text),
)
preferences = Table(
    "preferences", metadata,
    Column("user_id", String(64), primary_key=True),
    Column("key", String(64), primary_key=True),
    Column("value", Text),
    Column("source", String(32)),
    Column("updated_at", DateTime(timezone=True)),
)
decisions = Table(
    "decisions", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", String(64), nullable=False, index=True),
    Column("created_at", DateTime(timezone=True)),
    Column("scenario", String(64)),
    Column("recommendation_id", Integer),
    Column("system_choice", String(64)),
    Column("human_choice", String(64)),
    Column("decided_by", String(16)),
    Column("weights", Text),
)
learned_params = Table(
    "learned_params", metadata,
    Column("user_id", String(64), primary_key=True),
    Column("key", String(64), primary_key=True),
    Column("value", Text),
    Column("updated_at", DateTime(timezone=True)),
)
learning_log = Table(
    "learning_log", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", String(64), nullable=False, index=True),
    Column("created_at", DateTime(timezone=True)),
    Column("kind", String(32)),
    Column("detail", Text),
)
TABLES = {t.name: t for t in (profile, meal_events, recommendations, feedback, preferences, decisions,
                              learned_params, learning_log)}


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _ts(value) -> datetime:
    return pd.Timestamp(value).to_pydatetime()


def _meal_row(r) -> dict:
    d = dict(r._mapping)
    d["meal_time"] = str(pd.Timestamp(d["meal_time"]))
    d["foods"] = json.loads(d.get("foods") or "[]")
    return d


# ----------------------------------------------------------------------------- long-term memory
class LongTermMemory:
    """Persistent memory. `url` is a SQLAlchemy URL or a file path (→ SQLite)."""

    def __init__(self, url: str | Path = config.MEMORY_DB, engine: Engine | None = None):
        if engine is None:
            url = str(url)
            if "://" not in url:
                path = Path(url)
                path.parent.mkdir(parents=True, exist_ok=True)
                url = f"sqlite:///{path}"
            options = {"connect_args": {"check_same_thread": False}} if url.startswith("sqlite") else {"pool_pre_ping": True}
            engine = create_engine(url, **options)
        self.engine = engine
        metadata.create_all(engine)  # no-op when the tables exist (e.g. created by migrations)

    @property
    def dialect(self) -> str:
        return self.engine.dialect.name

    def _upsert(self, conn, table: Table, values: dict, keys: list[str], update_cols: list[str]) -> None:
        if self.dialect == "postgresql":
            from sqlalchemy.dialects.postgresql import insert as dialect_insert
        else:
            from sqlalchemy.dialects.sqlite import insert as dialect_insert
        stmt = dialect_insert(table).values(**values)
        conn.execute(stmt.on_conflict_do_update(index_elements=keys, set_={c: stmt.excluded[c] for c in update_cols}))

    # -- housekeeping
    def reset(self, user_id: str | None = None) -> None:
        """Forget everything (all users, ids restart) or everything about one user."""
        order = (feedback, decisions, recommendations, meal_events, preferences, learned_params, learning_log, profile)
        with self.engine.begin() as conn:
            if user_id is not None:
                for t in order:
                    conn.execute(delete(t).where(t.c.user_id == user_id))
            elif self.dialect == "postgresql":
                conn.execute(text("TRUNCATE " + ", ".join(t.name for t in order) + " RESTART IDENTITY CASCADE"))
            else:
                for t in order:
                    conn.execute(delete(t))
                if conn.execute(text("SELECT name FROM sqlite_master WHERE name='sqlite_sequence'")).first():
                    conn.execute(text("DELETE FROM sqlite_sequence"))

    def close(self) -> None:
        self.engine.dispose()

    def counts(self, user_id: str | None = None) -> dict:
        out = {}
        with self.engine.connect() as conn:
            for name, t in TABLES.items():
                q = select(func.count()).select_from(t)
                if user_id is not None:
                    q = q.where(t.c.user_id == user_id)
                out[name] = conn.execute(q).scalar_one()
        return out

    def table(self, name: str, limit: int = 50, user_id: str | None = None) -> pd.DataFrame:
        t = TABLES[name]  # KeyError for unknown names: no SQL is built from user input
        order = t.c.id.desc() if "id" in t.c else t.c.updated_at.desc()
        q = select(t).order_by(order).limit(limit)
        if user_id is not None:
            q = q.where(t.c.user_id == user_id)
        with self.engine.connect() as conn:
            return pd.read_sql(q, conn)

    # -- profile
    def upsert_profile(self, profile_data: dict, consent_media: bool = False) -> None:
        with self.engine.begin() as conn:
            self._upsert(conn, profile, {"user_id": profile_data["user_id"], "data": json.dumps(profile_data),
                                         "consent_media": bool(consent_media), "updated_at": _now()},
                         ["user_id"], ["data", "consent_media", "updated_at"])

    def get_profile(self, user_id: str) -> dict | None:
        with self.engine.connect() as conn:
            row = conn.execute(select(profile.c.data, profile.c.consent_media).where(profile.c.user_id == user_id)).first()
        return None if row is None else {**json.loads(row.data), "consent_media": bool(row.consent_media)}

    # -- meal events (write)
    def save_meal_event(self, user_id: str, ev: dict, consent_media: bool = False) -> int:
        """Store derived meal features. The raw photo path is kept only with consent."""
        values = {"user_id": user_id, "meal_time": _ts(ev["time"]), "meal_type": ev.get("meal_type"),
                  "carbs": ev.get("carbs"), "protein": ev.get("protein"), "fiber": ev.get("fiber"),
                  "foods": json.dumps(ev.get("foods", [])), "mean_mets": ev.get("mean_mets"),
                  "rise": ev.get("rise"), "peak": ev.get("peak"),
                  "activity": ev.get("activity"), "importance": ev.get("importance"),
                  "photo_path": ev.get("photo_path") if consent_media else None, "source": ev.get("source", "live")}
        with self.engine.begin() as conn:
            self._upsert(conn, meal_events, values, ["user_id", "meal_time"], ["foods", "importance", "source", "mean_mets"])
            return conn.execute(select(meal_events.c.id).where(
                meal_events.c.user_id == user_id, meal_events.c.meal_time == values["meal_time"])).scalar_one()

    def consolidate_history(self, user_id: str, history: pd.DataFrame) -> int:
        """Write earlier perceived meals that are not in memory yet (replayed days)."""
        if history.empty:
            return 0
        with self.engine.connect() as conn:
            known = {pd.Timestamp(t) for t in conn.execute(
                select(meal_events.c.meal_time).where(meal_events.c.user_id == user_id)).scalars()}
        n = 0
        for _, h in history.iterrows():
            if not h["plausible"] or pd.Timestamp(h["time"]) in known:
                continue
            activity = "sedentary" if (h["mean_mets"] or 0) < config.SEDENTARY_METS else "light/active"
            self.save_meal_event(user_id, {"time": h["time"], "meal_type": h["meal_type"], "carbs": h["carbs"],
                                           "protein": h["protein"], "fiber": h["fiber"], "rise": h["delta"],
                                           "peak": h["peak"], "activity": activity, "mean_mets": h["mean_mets"],
                                           "source": "replay history"})
            n += 1
        return n

    # -- meal events (retrieve)
    def similar_meals(self, user_id: str, meal_type: str, carbs: float, before, k: int = 3,
                      tolerance: float = 25) -> list[dict]:
        m = meal_events.c
        q = (select(m.meal_time, m.meal_type, m.carbs, m.foods, m.rise, m.peak, m.activity, m.source)
             .where(m.user_id == user_id, m.meal_type == meal_type, m.meal_time < _ts(before),
                    func.abs(m.carbs - carbs) <= tolerance)
             .order_by(func.abs(m.carbs - carbs), m.meal_time.desc()).limit(k))
        with self.engine.connect() as conn:
            return [_meal_row(r) for r in conn.execute(q)]

    def stable_meals(self, user_id: str, meal_type: str, before, max_rise: float = config.STABLE_DELTA,
                     k: int | None = None) -> list[dict]:
        """Earlier meals of the same type that did NOT raise glucose (personal evidence). Same definition as
        Reasoning rule R10: same meal type, rise below the stable threshold, before the current meal."""
        m = meal_events.c
        q = (select(m.meal_time, m.meal_type, m.carbs, m.foods, m.rise, m.peak, m.activity, m.mean_mets, m.source)
             .where(m.user_id == user_id, m.meal_type == meal_type, m.meal_time < _ts(before), m.rise < max_rise)
             .order_by(m.meal_time.desc()))
        if k is not None:
            q = q.limit(k)
        with self.engine.connect() as conn:
            return [_meal_row(r) for r in conn.execute(q)]

    # -- recommendations and feedback
    def save_recommendation(self, user_id: str, scenario: str, decision: str, action: str | None,
                            message: str, rules: list[str]) -> int:
        with self.engine.begin() as conn:
            res = conn.execute(recommendations.insert().values(
                user_id=user_id, created_at=_now(), scenario=scenario, decision=decision, action=action,
                message=message, rules=json.dumps(rules), status="delivered"))
            return int(res.inserted_primary_key[0])

    def record_feedback(self, recommendation_id: int, user_id: str, response: str, note: str | None = None,
                        barriers: list[str] | None = None, context: str | None = None) -> None:
        with self.engine.begin() as conn:
            conn.execute(feedback.insert().values(
                recommendation_id=recommendation_id, user_id=user_id, created_at=_now(), response=response,
                note=redact(note), barriers=json.dumps(barriers or [])))
            conn.execute(update(recommendations).where(recommendations.c.id == recommendation_id).values(status=response))
            for b in barriers or []:
                if not b.startswith("context:"):
                    self._upsert(conn, preferences, {"user_id": user_id, "key": f"barrier:{b}",
                                                     "value": context or "reported by user", "source": "feedback",
                                                     "updated_at": _now()}, ["user_id", "key"], ["value", "updated_at"])

    def set_preference(self, user_id: str, key: str, value: str, source: str) -> None:
        with self.engine.begin() as conn:
            self._upsert(conn, preferences, {"user_id": user_id, "key": key, "value": value, "source": source,
                                             "updated_at": _now()}, ["user_id", "key"], ["value", "updated_at"])

    def preferences(self, user_id: str) -> dict:
        with self.engine.connect() as conn:
            rows = conn.execute(select(preferences.c.key, preferences.c.value).where(preferences.c.user_id == user_id))
            return {r.key: r.value for r in rows}

    def action_feedback(self, user_id: str) -> dict:
        """How the user responded to each kind of action before: {action: {response: count}}."""
        r, f = recommendations.c, feedback.c
        q = (select(r.action, f.response, func.count().label("n"))
             .select_from(feedback.join(recommendations, recommendations.c.id == feedback.c.recommendation_id))
             .where(f.user_id == user_id).group_by(r.action, f.response))
        out: dict = {}
        with self.engine.connect() as conn:
            for row in conn.execute(q):
                out.setdefault(row.action, {})[row.response] = row.n
        return out

    def last_recommendation(self, user_id: str) -> dict | None:
        with self.engine.connect() as conn:
            row = conn.execute(select(recommendations).where(recommendations.c.user_id == user_id)
                               .order_by(recommendations.c.id.desc()).limit(1)).first()
        if row is None:
            return None
        d = dict(row._mapping)
        d["created_at"] = d["created_at"].isoformat() if d.get("created_at") else None
        return d

    def recommendation(self, recommendation_id: int) -> dict | None:
        with self.engine.connect() as conn:
            row = conn.execute(select(recommendations).where(recommendations.c.id == recommendation_id)).first()
        return None if row is None else dict(row._mapping)

    # -- meal log (training data for Learning, evidence for Reasoning)
    def meal_log(self, user_id: str, before=None) -> pd.DataFrame:
        """All stored meals (optionally only those before a time), oldest first."""
        m = meal_events.c
        q = select(m.meal_time, m.meal_type, m.carbs, m.protein, m.fiber, m.foods, m.mean_mets, m.rise, m.peak,
                   m.activity, m.source).where(m.user_id == user_id)
        if before is not None:
            q = q.where(m.meal_time < _ts(before))
        with self.engine.connect() as conn:
            rows = [_meal_row(r) for r in conn.execute(q.order_by(m.meal_time))]
        return pd.DataFrame(rows, columns=["meal_time", "meal_type", "carbs", "protein", "fiber", "foods", "mean_mets",
                                           "rise", "peak", "activity", "source"])

    # -- human decisions (the DSS element's final step)
    def save_decision(self, user_id: str, scenario: str, recommendation_id: int | None, system_choice: str | None,
                      human_choice: str | None, decided_by: str, weights: dict) -> int:
        with self.engine.begin() as conn:
            res = conn.execute(decisions.insert().values(
                user_id=user_id, created_at=_now(), scenario=scenario, recommendation_id=recommendation_id,
                system_choice=system_choice, human_choice=human_choice, decided_by=decided_by,
                weights=json.dumps({k: round(float(v), 4) for k, v in weights.items()})))
            return int(res.inserted_primary_key[0])

    # -- learned parameters (written by Learning, read back here)
    def get_param(self, user_id: str, key: str, default=None):
        with self.engine.connect() as conn:
            row = conn.execute(select(learned_params.c.value).where(
                learned_params.c.user_id == user_id, learned_params.c.key == key)).first()
        return default if row is None else json.loads(row.value)

    def set_param(self, user_id: str, key: str, value) -> None:
        with self.engine.begin() as conn:
            self._upsert(conn, learned_params, {"user_id": user_id, "key": key, "value": json.dumps(value),
                                                "updated_at": _now()}, ["user_id", "key"], ["value", "updated_at"])

    def log_learning(self, user_id: str, kind: str, detail: dict) -> int:
        with self.engine.begin() as conn:
            res = conn.execute(learning_log.insert().values(user_id=user_id, created_at=_now(), kind=kind,
                                                            detail=json.dumps(detail, default=str)))
            return int(res.inserted_primary_key[0])

    def learning_history(self, user_id: str, kind: str | None = None) -> list[dict]:
        q = select(learning_log).where(learning_log.c.user_id == user_id)
        if kind:
            q = q.where(learning_log.c.kind == kind)
        with self.engine.connect() as conn:
            return [{"id": r.id, "created_at": r.created_at, "kind": r.kind, **json.loads(r.detail)}
                    for r in conn.execute(q.order_by(learning_log.c.id))]


# ----------------------------------------------------------------------------- the Memory stage
@dataclass
class MemoryStore:
    """Resources the Memory stage works with: both memories and the user they belong to."""
    ltm: LongTermMemory
    stm: ShortTermMemory
    user_id: str
    consent_media: bool = False


@dataclass
class MemoryResult:
    attention: object                      # upstream AttentionResult (input of this stage)
    enabled: bool                          # False = counterfactual run without long-term memory
    retrieved: dict = field(default_factory=dict)
    written: list = field(default_factory=list)
    working: dict = field(default_factory=dict)
    counts: dict = field(default_factory=dict)

    @property
    def perception(self):
        return self.attention.perception


def remember(attention, store: MemoryStore, persist: bool = True, enabled: bool = True,
             source: str = "live", stable_delta: float = config.STABLE_DELTA) -> MemoryResult:
    """Store what this cycle perceived and retrieve what later stages need.

    Writes: earlier replayed meals (consolidation) and the current meal with its attention score.
    Retrieves: preferences and barriers, feedback history, similar and stable meals of the same type,
    the full meal log before this meal (training data and evidence) and the last recommendation.
    """
    perc = attention.perception
    ltm, stm, uid = store.ltm, store.stm, store.user_id
    written = []
    stm.observe(perc.signal)
    stm.selected = attention.selected
    stm.intermediate = {"data_quality": perc.quality["score"], "glucose_now": perc.glucose.get("current"),
                        "trend": perc.glucose.get("trend"), "focus": attention.focus["item"] if attention.focus else None}
    meal = perc.meal
    if persist:
        n_hist = ltm.consolidate_history(uid, perc.history)
        if n_hist:
            written.append(f"{n_hist} earlier replayed meals consolidated into meal_events")
        if meal is not None and meal["plausible"] and meal["response"].get("complete"):
            ev_id = ltm.save_meal_event(uid, {
                "time": meal["time"], "meal_type": meal["meal_type"], "carbs": meal["carbs"],
                "protein": meal["protein"], "fiber": meal["fiber"], "foods": sorted(meal["foods"]["foods"]),
                "rise": meal["response"]["delta"], "peak": meal["response"]["peak"],
                "activity": meal["post_meal_activity"]["level"],
                "mean_mets": meal["post_meal_activity"]["mean_mets"],
                "importance": attention.meal_score["score"] if attention.meal_score else None,
                "photo_path": perc.photo_path if store.consent_media else None, "source": source},
                consent_media=store.consent_media)
            written.append(f"meal_events #{ev_id}: {meal['meal_type']} {meal['time']:%m-%d %H:%M} "
                           f"(photo path {'stored' if store.consent_media else 'NOT stored — no consent'})")

    before = meal["time"] if meal is not None else perc.t
    if enabled:
        prefs = ltm.preferences(uid)
        retrieved = {
            "preferences": prefs,
            "barriers": {k: v for k, v in prefs.items() if k.startswith("barrier:")},
            "action_feedback": ltm.action_feedback(uid),
            "last_recommendation": ltm.last_recommendation(uid),
            "meal_log": ltm.meal_log(uid, before=before),
            "similar_meals": [], "stable_meals": [],
        }
        focus_is_meal = bool(attention.focus) and attention.focus.get("category") == "post-meal response"
        if meal is not None:
            # retrieval is driven by Attention: similar/stable meals are looked up for the meal it selected,
            # and for an ignored meal only the stable history (to confirm that no change is needed)
            retrieved["stable_meals"] = ltm.stable_meals(uid, meal["meal_type"], meal["time"], max_rise=stable_delta)
            if focus_is_meal:
                retrieved["similar_meals"] = ltm.similar_meals(uid, meal["meal_type"], meal["carbs"] or 0, meal["time"])
    else:
        retrieved = {"preferences": {}, "barriers": {}, "action_feedback": {}, "last_recommendation": None,
                     "meal_log": ltm.meal_log(uid, before=pd.Timestamp("1900-01-01")),
                     "similar_meals": [], "stable_meals": []}
    n_items = sum(1 for k, v in retrieved.items() if (len(v) if hasattr(v, "__len__") else v))
    stm.log("memory", f"retrieved {n_items} item groups; wrote {len(written)}" + ("" if enabled else " (memory off)"))
    return MemoryResult(attention=attention, enabled=enabled, retrieved=retrieved, written=written,
                        working=stm.snapshot(), counts=ltm.counts(uid))
