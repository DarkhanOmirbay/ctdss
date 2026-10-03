"""Paths and thresholds shared by all Ward modules.

Glucose thresholds follow the CGM metrics used in the ADA Standards of Care
(target range 70-180 mg/dL, level-1 low < 70, level-2 low < 54, level-2 high > 250).
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.environ.get("WARD_DATA_DIR", ROOT / "data"))
CGM_DIR = DATA_DIR / "cgmacros"
CGM_CSV = CGM_DIR / "CGMacros-036.csv"
BIO_CSV = CGM_DIR / "bio_036.csv"
DEMO_DIR = DATA_DIR / "demo_inputs"
SCENARIOS_JSON = DEMO_DIR / "scenarios.json"
OUTPUT_DIR = Path(os.environ.get("WARD_OUTPUT_DIR", ROOT / "outputs"))
MEMORY_DB = OUTPUT_DIR / "ward_memory.db"

PERSONA_ID = 36

# --- glucose (mg/dL) ---
TARGET_LOW = 70
TARGET_HIGH = 180
LOW_L2 = 54
HIGH_L2 = 250
SENSOR_MIN, SENSOR_MAX = 40, 400   # Libre Pro / Dexcom G6 reporting limits

# --- perception ---
RESAMPLE = "5min"
MAX_INTERP_GAP_MIN = 15            # interpolate only short gaps; longer gaps stay missing
BASELINE_MIN = 30                  # pre-meal baseline window
POSTMEAL_MIN = 120                 # post-meal response window
SEDENTARY_METS = 1.5               # mean METs below this = sedentary
ACTIVE_METS = 3.0                  # minutes at >= 3 METs count as active

# --- attention ---
SPIKE_DELTA = 50                   # post-meal rise treated as a spike
STABLE_DELTA = 30                  # rise below this (and peak < 180) is a stable response
LOW_MIN_DURATION = 15              # minutes below 70 that count as a low episode
QUALITY_THRESHOLD = 0.6            # data-quality score needed for an autonomous decision
IMAGE_CONFIDENCE = 0.5             # image label below this is treated as uncertain

# --- memory ---
STM_READINGS = 36                  # 3 h of 5-minute readings kept in working memory
