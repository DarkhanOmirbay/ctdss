"""Memory: short-term (current session) and long-term (SQL database, survives restarts).

Short-term memory keeps the latest readings, input, selected items, intermediate results
and the current recommendation. Long-term memory keeps the profile, every perceived meal
response, delivered recommendations, user feedback and learned preferences. What is
stored in long-term memory changes later decisions (see knowledge.rank_actions).

Long-term memory uses SQLAlchemy Core, so the same code runs on SQLite (notebook, CLI,
tests) and on PostgreSQL (the web application).
"""
from __future__ import annotations

import json
import re
from collections import deque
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
TABLES = {t.name: t for t in (profile, meal_events, recommendations, feedback, preferences)}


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
        order = (feedback, recommendations, meal_events, preferences, profile)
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
                  "foods": json.dumps(ev.get("foods", [])), "rise": ev.get("rise"), "peak": ev.get("peak"),
                  "activity": ev.get("activity"), "importance": ev.get("importance"),
                  "photo_path": ev.get("photo_path") if consent_media else None, "source": ev.get("source", "live")}
        with self.engine.begin() as conn:
            self._upsert(conn, meal_events, values, ["user_id", "meal_time"], ["foods", "importance", "source"])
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
                                           "peak": h["peak"], "activity": activity, "source": "replay history"})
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
                     k: int = 5) -> list[dict]:
        """Earlier meals of the same type that did NOT raise glucose (personal evidence)."""
        m = meal_events.c
        q = (select(m.meal_time, m.meal_type, m.carbs, m.foods, m.rise, m.peak, m.activity, m.source)
             .where(m.user_id == user_id, m.meal_type == meal_type, m.meal_time < _ts(before),
                    m.rise < max_rise, m.foods != "[]")
             .order_by(m.meal_time.desc()).limit(k))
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
