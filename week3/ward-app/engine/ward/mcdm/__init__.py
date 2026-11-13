"""Assignment 4: multi-criteria decision support (WSM and TOPSIS) over Ward's routine coaching actions."""
from .context import DECISION_STATUS, scenario_from_ward
from .data_io import export_csv, export_json, load_demo_data
from .eligibility import REQUIREMENTS, STATUSES, evaluate_eligibility
from .model import POLICY_VERSION, run_analysis
from .validation import ValidationError, normalize_weights, validate_inputs

# weight presets used for the sensitivity analysis (order: relevance, preference, support, time, effort)
PRESETS = {
    "Baseline": [0.30, 0.25, 0.20, 0.15, 0.10],
    "Time-focused": [0.10, 0.10, 0.10, 0.50, 0.20],
    "Relevance-focused": [0.70, 0.10, 0.10, 0.05, 0.05],
}
