"""DSS element, step "alternatives → criteria": build the decision matrix from the cognitive cycle.

Nothing in the matrix is typed in by hand except the action catalogue's time and effort ratings (which the user
can edit). Every other value comes from an earlier stage:

| criterion            | direction | where it comes from                                                         |
|----------------------|-----------|-----------------------------------------------------------------------------|
| benefit_mgdl         | benefit   | Learning's personal rise model + nutrient table + knowledge graph alternatives |
|                      |           | (food order: literature prior, Shukla et al. 2015)                          |
| acceptance           | benefit   | Learning's Beta posterior for this action after this meal type             |
| evidence             | benefit   | Memory → Reasoning rule R10 (earlier stable meals with the same change)     |
| extra_time_min       | cost      | action catalogue (editable)                                                 |
| effort               | cost      | action catalogue rating 0-10 (editable)                                     |
| risk                 | cost      | Reasoning rule R11 (walking while glucose is low and falling)               |
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
import pandas as pd

from .. import config

CRITERIA = [
    {"key": "benefit_mgdl", "label": "Expected glucose reduction", "unit": "mg/dL", "direction": "benefit",
     "source": "Learning: personal rise model + nutrient table (food order: literature prior)"},
    {"key": "acceptance", "label": "Acceptance likelihood", "unit": "0–1", "direction": "benefit",
     "source": "Learning: Beta posterior from your feedback"},
    {"key": "evidence", "label": "Personal evidence", "unit": "0–1", "direction": "benefit",
     "source": "Memory → Reasoning R10: earlier stable meals with the same change"},
    {"key": "extra_time_min", "label": "Extra time", "unit": "min", "direction": "cost",
     "source": "Action catalogue (editable)"},
    {"key": "effort", "label": "Effort", "unit": "0–10", "direction": "cost",
     "source": "Action catalogue rating (editable)"},
    {"key": "risk", "label": "Safety risk", "unit": "0–1", "direction": "cost",
     "source": "Reasoning R11: walking while glucose is low and falling"},
]
KEYS = [c["key"] for c in CRITERIA]
BENEFIT = np.array([c["direction"] == "benefit" for c in CRITERIA])
LABELS = {c["key"]: c["label"] for c in CRITERIA}


@lru_cache(maxsize=1)
def load_actions() -> pd.DataFrame:
    return pd.read_csv(config.ACTIONS_CSV, encoding="utf-8").set_index("action_id")


@lru_cache(maxsize=1)
def load_nutrients() -> pd.DataFrame:
    return pd.read_csv(config.NUTRIENTS_CSV, encoding="utf-8").set_index("food")


@dataclass
class DSSProblem:
    alternatives: pd.DataFrame      # index action_id: label, feasible, blocked_reason, mechanism, detail, source
    matrix: pd.DataFrame            # index action_id, columns KEYS (raw values)
    uncertainty: dict               # action_id -> {"benefit": (low, mode, high), "beta": (a, b)}
    meal_type: str | None
    reference_rise: float
    notes: list = field(default_factory=list)

    def feasible_ids(self) -> list[str]:
        return list(self.alternatives.index[self.alternatives["feasible"]])


def _nutrients(food: str) -> pd.Series | None:
    n = load_nutrients()
    return n.loc[food] if food in n.index else None


def _and(items) -> str:
    """'a', 'a and b', 'a, b and c'."""
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1] if items else ""


def _sum(foods, col) -> float:
    return float(sum(_nutrients(f)[col] for f in foods if _nutrients(f) is not None))


def swap_plans(reasoning, model) -> list[dict]:
    """Every knowledge-graph alternative turned into a concrete swap with its nutrient change."""
    kb_foods = reasoning.facts.get("foods", [])
    contrib = list(reasoning.facts.get("contributors", {}))
    alts = reasoning.facts.get("alternatives", {})
    evidence_foods = set()
    for m in reasoning.memory.retrieved.get("stable_meals", []):
        evidence_foods |= set(m.get("foods") or [])
    plans = []
    for source, options in alts.items():
        is_dish = source not in contrib and source in kb_foods
        replaced = [c for c in contrib if is_dish] if is_dish else [source]
        for alt in options:
            if alt in kb_foods or _nutrients(alt) is None or not any(_nutrients(r) is not None for r in replaced):
                continue
            d = {"carbs": _nutrients(alt)["carbs_g"] - _sum(replaced, "carbs_g"),
                 "fiber": _nutrients(alt)["fiber_g"] - _sum(replaced, "fiber_g"),
                 "protein": _nutrients(alt)["protein_g"] - _sum(replaced, "protein_g")}
            plans.append({"alternative": alt, "replaces": replaced, "delta": d,
                          "personal_evidence": alt in evidence_foods,
                          "reduction": -model.effect(d) if model else None})
    best = {}
    for p in plans:                                     # one plan per alternative food
        k = p["alternative"]
        if k not in best or len(p["replaces"]) > len(best[k]["replaces"]):
            best[k] = p
    return sorted(best.values(), key=lambda p: (not p["personal_evidence"], -(p["reduction"] or 0)))


def benefit_estimate(action: str, reasoning, model, rise: float) -> tuple[float, tuple, str, str]:
    """(estimate mg/dL, (low, mode, high), plan, basis) — how much lower the next similar meal's rise would be."""
    meal = reasoning.perception.meal or {}
    carbs = float(meal.get("carbs") or 0)
    contrib = [c for c in reasoning.facts.get("contributors", {})]
    cap = max(rise, 0.0)
    clip = lambda v: float(np.clip(v, 0.0, cap))
    lo, mid, hi = config.MODEL_UNCERTAINTY

    def model_based(deltas: dict, what: str) -> tuple[float, tuple, str, str]:
        if model is None:                               # no personal model yet: proportional fallback
            share = -deltas.get("carbs", 0) / carbs if carbs > 0 else 0.0
            est = clip(rise * share)
            return est, (est * lo, est, est * hi), what, "proportional estimate (personal model not trained yet)"
        est = clip(-model.effect(deltas))
        return est, (clip(est * lo), est, clip(est * hi)), what, f"personal model v{model.version} ({model.n} meals)"

    if action == "post_meal_walk":
        mets0 = float((meal.get("post_meal_activity") or {}).get("mean_mets") or 1.2)
        d_mets = max(0.0, config.WALK_METS - mets0) * config.WALK_MINUTES / config.POSTMEAL_MIN
        if model is None:
            return 0.0, (0.0, 0.0, 0.0), "walk", "no personal activity estimate yet"
        return model_based({"mean_mets": d_mets},
                           f"activity after the meal {mets0:.2f} → {mets0 + d_mets:.2f} METs (+{d_mets:.2f})")
    if action == "swap_alternative":
        plans = swap_plans(reasoning, model)
        if not plans:
            return 0.0, (0.0, 0.0, 0.0), "no alternative with known nutrients", "—"
        p = plans[0]
        d = p["delta"]
        what = (f"{p['alternative'].replace('_', ' ')} instead of {' + '.join(r.replace('_', ' ') for r in p['replaces'])}"
                f" (carbs {d['carbs']:+.0f} g, fibre {d['fiber']:+.1f} g)"
                + (" — it worked for you before" if p["personal_evidence"] else ""))
        return model_based(d, what)
    if action == "reduce_starch_portion":
        starch = [c for c in contrib if c in load_nutrients().index and "drink" not in c and c not in ("soda", "juice", "sweet_shake")]
        d = {"carbs": -config.PORTION_CUT * _sum(starch, "carbs_g"), "fiber": -config.PORTION_CUT * _sum(starch, "fiber_g")}
        return model_based(d, f"one third less {_and(s.replace('_', ' ') for s in starch)} (carbs {d['carbs']:+.0f} g)")
    if action == "water_instead_of_sugary_drink":
        drinks = [c for c in contrib if c in ("soda", "juice", "sweet_shake")]
        d = {"carbs": -_sum(drinks, "carbs_g")}
        return model_based(d, f"no {_and(x.replace('_', ' ') for x in drinks)} (carbs {d['carbs']:+.0f} g)")
    if action == "food_order":
        l, m, h = config.FOOD_ORDER_EFFECT
        return clip(m * rise), (clip(l * rise), clip(m * rise), clip(h * rise)), "vegetables and protein first", \
            f"literature prior: {int(l * 100)}–{int(h * 100)} % of the rise (Shukla et al. 2015, n = 11)"
    return 0.0, (0.0, 0.0, 0.0), "no change", "baseline: no change expected"


def build_problem(reasoning, state, ratings: pd.DataFrame | None = None, allow_blocked=(), max_time=None) -> DSSProblem:
    """Alternatives × criteria matrix for one cycle. `ratings` may override time/effort; `allow_blocked` lifts
    constraints (what-if); `max_time` adds a hard time limit (what-if)."""
    catalog = load_actions().copy()
    if ratings is not None:
        for col in ("extra_time_min", "effort"):
            catalog.loc[ratings.index, col] = ratings[col].astype(float)
    meal = reasoning.perception.meal or {}
    meal_type = meal.get("meal_type")
    rise = float(reasoning.facts.get("rise") or 0)
    rows, matrix, unc = [], [], {}
    for a in reasoning.candidates:
        est, band, detail, basis = benefit_estimate(a, reasoning, state.model, rise)
        beta = state.beta_params(a, meal_type)
        blocked = reasoning.blocked.get(a)
        if a in allow_blocked:
            blocked = None
        too_long = max_time is not None and float(catalog.loc[a, "extra_time_min"]) > max_time
        rows.append({"action_id": a, "label": catalog.loc[a, "label"],
                     "feasible": blocked is None and not too_long,
                     "blocked_reason": blocked or (f"takes longer than {max_time:g} min" if too_long else ""),
                     "mechanism": catalog.loc[a, "mechanism"], "detail": detail, "basis": basis,
                     "source": catalog.loc[a, "estimate_source"],
                     "evidence_examples": "; ".join(reasoning.evidence.get(a, {}).get("examples", []))})
        matrix.append({"action_id": a, "benefit_mgdl": round(est, 1), "acceptance": round(beta[0] / sum(beta), 3),
                       "evidence": reasoning.evidence.get(a, {}).get("score", 0.0),
                       "extra_time_min": float(catalog.loc[a, "extra_time_min"]),
                       "effort": float(catalog.loc[a, "effort"]), "risk": reasoning.risk.get(a, 0.0)})
        unc[a] = {"benefit": band, "beta": beta}
    alts = pd.DataFrame(rows).set_index("action_id")
    X = pd.DataFrame(matrix).set_index("action_id")[KEYS]
    notes = []
    if state.model is None:
        notes.append("Personal rise model not trained yet: carbohydrate changes use a proportional estimate.")
    if rise <= 0:
        notes.append("This meal did not raise glucose, so no alternative can lower it further (reduction capped at 0).")
    return DSSProblem(alternatives=alts, matrix=X, uncertainty=unc, meal_type=meal_type, reference_rise=rise,
                      notes=notes)
