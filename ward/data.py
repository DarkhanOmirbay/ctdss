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
