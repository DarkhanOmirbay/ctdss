"""Link from Assignment 3 to Assignment 4: derive the decision context from a Ward analysis.

Ward's decision sets the upstream status (only coaching may be ranked), the stored barriers decide whether
walking is feasible, and the perceived foods, expanded through the knowledge graph, decide which meal-related
actions apply. The criterion ratings themselves stay the illustrative teaching values.
"""
from __future__ import annotations

from ..knowledge import KnowledgeBase

# Ward decision → upstream status of the multi-criteria ranking
DECISION_STATUS = {
    "coaching": "routine_eligible",
    "safety_alert_and_professional_review": "safety_alert",
    "request_fingerstick_check": "confirmation_required",
    "request_more_data": "insufficient_data",
    "no_action": "no_action",
}

STARCH_GROUPS = {"refined_starch", "starchy_vegetable"}


def scenario_from_ward(decision: str, foods: list[str], excluded: list[str], preferences: dict[str, str],
                       kb: KnowledgeBase, title: str = "From your latest Ward analysis") -> dict:
    """Scenario dict accepted by `evaluate_eligibility`, plus the evidence behind every field."""
    status = DECISION_STATUS.get(decision, "insufficient_data")
    items = (set(foods) | kb.expand(foods)) - set(excluded)
    groups = {item: set(kb.objects(item, "belongs_to")) for item in items}
    starch = sorted(i for i, g in groups.items() if g & STARCH_GROUPS)
    drinks = sorted(i for i, g in groups.items() if "sugary_drink" in g)
    swaps = sorted(f"{i} → {a}" for i in items for a in kb.alternatives(i) if a not in items)
    walking_barrier = preferences.get("barrier:walking")

    scenario = {
        "id": "ward",
        "title": title,
        "status": status,
        "walking_feasible": walking_barrier is None,
        "alternative_available": bool(swaps),
        "meal_order_applicable": len([i for i in items if i not in drinks]) >= 2,
        "starch_present": bool(starch),
        "sugary_drink_present": bool(drinks),
        "water_available": True,
        "prohibited_actions": [],
        "max_time_min": None,
    }
    label = lambda xs: ", ".join(x.replace("_", " ") for x in xs) or "none"
    scenario["evidence"] = [
        f"Ward decision: {decision.replace('_', ' ')} → status {status.replace('_', ' ')}",
        f"Walking: {'blocked by the stored barrier “' + walking_barrier + '”' if walking_barrier else 'no stored barrier'}",
        f"Meal components (knowledge graph): {label(sorted(i for i in items if i not in drinks))}",
        f"Starch: {label(starch)} · sugary drink: {label(drinks)} · alternatives: {label(swaps[:3])}",
        "Water is assumed to be available.",
    ]
    scenario["rationale"] = "Derived from Ward's decision, its long-term memory and the perceived meal."
    return scenario
