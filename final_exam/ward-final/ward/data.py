"""Input: CGMacros CSV import and replay of the recording as a live stream.

The prototype has no live device. One CGMacros participant (P036, type 2 diabetes)
is replayed minute by minute, so at any analysis time Ward only sees data recorded
up to that moment.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path

import pandas as pd

from . import config

COLUMN_MAP = {
    "Timestamp": "timestamp",
    "Libre GL": "libre",
    "Dexcom GL": "dexcom",
    "HR": "hr",
    "Calories (Activity)": "activity_kcal",
    "METs": "mets",
    "Meal Type": "meal_type",
    "Calories": "calories",
    "Carbs": "carbs",
    "Protein": "protein",
    "Fat": "fat",
    "Fiber": "fiber",
    "Amount Consumed": "amount_pct",
    "Image path": "image_path",
}


@dataclass
class Persona:
    user_id: str
    participant: int
    age: int
    sex: str
    bmi: float
    hba1c: float
    fasting_glucose: float
    condition: str

    def to_dict(self) -> dict:
        return asdict(self)


def load_cgmacros(csv_path: Path | str = config.CGM_CSV) -> pd.DataFrame:
    """Read one participant file and normalise column names and units."""
    raw = pd.read_csv(csv_path)
    df = raw.drop(columns=[c for c in raw.columns if c.startswith("Unnamed")]).rename(columns=COLUMN_MAP)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["mets"] = df["mets"] / 10.0  # CGMacros stores METs x 10
    df["meal_type"] = (
        df["meal_type"].astype("string").str.strip().str.lower().replace({"snacks": "snack"})
    )
    return df.sort_values("timestamp").reset_index(drop=True)


def load_persona(bio_csv: Path | str = config.BIO_CSV, participant: int = config.PERSONA_ID) -> Persona:
    bio = pd.read_csv(bio_csv)
    bio.columns = [c.strip() for c in bio.columns]
    row = bio[bio["subject"] == participant].iloc[0]
    a1c = float(row["A1c PDL (Lab)"])
    condition = "type 2 diabetes" if a1c > 6.4 else "prediabetes" if a1c >= 5.7 else "no diabetes"
    return Persona(
        user_id=f"P{participant:03d}",
        participant=participant,
        age=int(row["Age"]),
        sex=str(row["Gender"]),
        bmi=round(float(row["BMI"]), 1),
        hba1c=a1c,
        fasting_glucose=float(row["Fasting GLU - PDL (Lab)"]),
        condition=condition,
    )


class GlucoseReplay:
    """Serves the recording as if it were arriving live (no future data leaks)."""

    def __init__(self, df: pd.DataFrame):
        self.df = df.set_index("timestamp")
        self.start, self.end = self.df.index.min(), self.df.index.max()

    def until(self, t) -> pd.DataFrame:
        return self.df.loc[: pd.Timestamp(t)]

    def window(self, start, end) -> pd.DataFrame:
        return self.df.loc[pd.Timestamp(start): pd.Timestamp(end)]

    def stream(self, start, end, step: str = config.RESAMPLE):
        """Yield one reading per step, the way a live CGM feed would arrive."""
        for ts, row in self.window(start, end).resample(step).first().iterrows():
            yield ts, row

    def meals(self, until=None) -> pd.DataFrame:
        m = self.df[self.df["meal_type"].notna()]
        return m if until is None else m.loc[: pd.Timestamp(until)]

    def meal_at(self, t) -> pd.Series:
        """Meal row logged nearest to time t (within 10 minutes)."""
        meals = self.meals()
        idx = meals.index.get_indexer([pd.Timestamp(t)], method="nearest")[0]
        row = meals.iloc[idx]
        if abs(row.name - pd.Timestamp(t)) > pd.Timedelta("10min"):
            raise KeyError(f"no meal logged near {t}")
        return row


# ----------------------------------------------------------------------------- own data (template upload)
TEMPLATE_COLUMNS = {
    "timestamp": "date and time, e.g. 2024-05-01 12:05",
    "glucose_primary": "CGM glucose in mg/dL (required)",
    "glucose_backup": "second sensor in mg/dL (optional)",
    "heart_rate": "beats per minute (optional)",
    "mets": "activity in METs, e.g. 1.2 sitting, 3.3 easy walking (optional)",
    "meal_type": "breakfast / lunch / dinner / snack on the row where a meal was eaten",
    "carbs": "grams of carbohydrate in that meal", "protein": "grams", "fat": "grams", "fiber": "grams",
}


class TemplateError(ValueError):
    """Raised with a list of readable problems when an uploaded file does not follow the template."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("; ".join(problems))


def load_template_csv(source) -> pd.DataFrame:
    """Read a CSV that follows data/templates/cgm_template.csv and map it to Ward's internal columns."""
    try:
        raw = pd.read_csv(source)
    except Exception as exc:  # unreadable file
        raise TemplateError([f"could not read the file as CSV ({type(exc).__name__})"])
    raw.columns = [str(c).strip().lower() for c in raw.columns]
    problems = [f"missing column '{c}'" for c in ("timestamp", "glucose_primary") if c not in raw.columns]
    if problems:
        raise TemplateError(problems)
    df = pd.DataFrame({"timestamp": pd.to_datetime(raw["timestamp"], errors="coerce")})
    bad_time = int(df["timestamp"].isna().sum())
    if bad_time:
        problems.append(f"{bad_time} row(s) with an unreadable timestamp")
    num = lambda c: pd.to_numeric(raw[c], errors="coerce") if c in raw.columns else pd.Series(float("nan"), index=raw.index)
    df["dexcom"], df["libre"] = num("glucose_primary"), num("glucose_backup")
    df["hr"], df["mets"] = num("heart_rate"), num("mets")
    df["activity_kcal"] = float("nan")
    meal = raw["meal_type"] if "meal_type" in raw.columns else pd.Series(pd.NA, index=raw.index)
    df["meal_type"] = meal.astype("string").str.strip().str.lower().replace({"snacks": "snack", "": pd.NA})
    for c in ("carbs", "protein", "fat", "fiber"):
        df[c] = num(c)
    df["calories"] = 4 * df["carbs"].fillna(0) + 4 * df["protein"].fillna(0) + 9 * df["fat"].fillna(0)
    df.loc[df["meal_type"].isna(), "calories"] = float("nan")
    df["amount_pct"], df["image_path"] = float("nan"), pd.NA
    if df["dexcom"].notna().sum() < 36:
        problems.append("fewer than 36 glucose readings (3 hours) — not enough to analyse")
    if df["meal_type"].notna().sum() == 0:
        problems.append("no meal rows (meal_type is empty everywhere)")
    if problems:
        raise TemplateError(problems)
    return df.dropna(subset=["timestamp"]).sort_values("timestamp").reset_index(drop=True)


def upload_persona(user_id: str = "U001") -> Persona:
    """Profile for uploaded data: unknown clinical details are stated as unknown, never invented."""
    return Persona(user_id=user_id, participant=0, age=0, sex="unknown", bmi=float("nan"), hba1c=float("nan"),
                   fasting_glucose=float("nan"), condition="not provided")
