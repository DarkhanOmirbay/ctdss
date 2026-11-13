"""Paths, thresholds and model settings shared by all Ward modules.

Glucose thresholds follow the CGM metrics used in the ADA Standards of Care
(target range 70-180 mg/dL, level-1 low < 70, level-2 low < 54, level-2 high > 250).
Values marked "assumption" are design choices of this prototype; the user can change the main ones in the UI.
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
DSS_DIR = DATA_DIR / "dss"
ACTIONS_CSV = DSS_DIR / "actions.csv"
NUTRIENTS_CSV = DSS_DIR / "food_nutrients.csv"
TEMPLATE_DIR = DATA_DIR / "templates"
OUTPUT_DIR = Path(os.environ.get("WARD_OUTPUT_DIR", ROOT / "outputs"))
MEMORY_DB = OUTPUT_DIR / "ward_memory.db"
REPORT_DIR = OUTPUT_DIR / "reports"      # Action: PDF reports
OUTBOX_DIR = OUTPUT_DIR / "outbox"       # Action: notifications (.json + .eml)
CALENDAR_DIR = OUTPUT_DIR / "calendar"   # Action: reminders (.ics)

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
SPIKE_DELTA = 50                   # assumption: post-meal rise treated as a spike (UI parameter)
STABLE_DELTA = 30                  # assumption: rise below this (and peak < 180) is a stable response (UI parameter)
LOW_MIN_DURATION = 15              # minutes below 70 that count as a low episode
QUALITY_THRESHOLD = 0.6            # data-quality score needed for an autonomous decision
IMAGE_CONFIDENCE = 0.5             # image label below this is treated as uncertain
SELECT_THRESHOLD = 0.4             # attention score needed to be selected (UI parameter)

# --- memory ---
STM_READINGS = 36                  # 3 h of 5-minute readings kept in working memory
ACTIVE_AFTER_MEAL_METS = 2.0       # stored meal counts as "active afterwards" at this mean METs

# --- decision (DSS) ---
WALK_MINUTES = 20                  # the walk alternative: 20 min ...
WALK_METS = 3.3                    # ... at about 3.3 METs (easy walking, Compendium of Physical Activities)
PORTION_CUT = 1 / 3                # the smaller-portion alternative removes a third of the starch
FOOD_ORDER_EFFECT = (0.10, 0.25, 0.40)  # share of the rise removed (low, likely, high); Shukla et al. 2015 report
                                        # 17-37 % lower glucose at 30-120 min (n = 11) - a literature prior
MODEL_UNCERTAINTY = (0.5, 1.0, 1.5)     # model-based estimates are sampled between 50 % and 150 % (Monte Carlo)
POLICY_WEIGHTS = {                 # the system's own decision policy (Decision-making, T5); user can override
    "benefit_mgdl": 0.30,          # expected glucose reduction comes first (health effect)
    "acceptance": 0.20,            # an action the person will not do has no effect
    "evidence": 0.15,              # this person's own stored results
    "extra_time_min": 0.10,
    "effort": 0.15,
    "risk": 0.10,
}
MC_DRAWS = 2000
RANDOM_SEED = 7

# --- learning ---
MIN_MEALS_FOR_MODEL = 8            # the personal rise model is fitted once at least 8 meals are stored
RIDGE_ALPHA = 1.0
BETA_PRIOR = (1.0, 1.0)            # uniform prior for "will this person accept this action?"
POLICY_LEARNING_RATE = 0.2         # how far one human override moves the policy weights
MIN_POLICY_WEIGHT = 0.02
