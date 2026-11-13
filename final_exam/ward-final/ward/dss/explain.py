"""DSS element, step "recommendation": why this alternative — contributions and the runners-up."""
from __future__ import annotations

import pandas as pd

from .criteria import KEYS, LABELS


def _fmt_value(key: str, v: float) -> str:
    if key == "benefit_mgdl":
        return f"{v:.0f} mg/dL lower rise"
    if key == "extra_time_min":
        return f"{v:.0f} min extra"
    if key in ("acceptance", "evidence", "risk"):
        return f"{LABELS[key].lower()} {v:.2f}"
    return f"{LABELS[key].lower()} {v:.0f}/10"


def explain(result, problem) -> dict:
    """Contribution of each criterion to the winner, and where it wins or loses against #2 and #3."""
    t, c = result.table, result.contributions
    rec = result.recommended
    parts = c.loc[rec].sort_values(ascending=False)
    strongest = [k for k in parts.index if parts[k] > 0.005][:2]
    rows = []
    for other in result.runners_up:
        for k in KEYS:
            rows.append({"versus": t.loc[other, "label"], "versus_id": other, "criterion": LABELS[k],
                         "recommended": float(t.loc[rec, k]), "runner_up": float(t.loc[other, k]),
                         "contribution_gap": round(float(c.loc[rec, k] - c.loc[other, k]), 4)})
    deltas = pd.DataFrame(rows)
    sentence = f"{t.loc[rec, 'label']} is recommended (WSM {t.loc[rec, 'wsm']:.2f})"
    if strongest:
        sentence += ": its biggest contributions are " + " and ".join(
            f"{LABELS[k].lower()} (+{parts[k]:.2f}; {_fmt_value(k, float(t.loc[rec, k]))})" for k in strongest)
    if result.runners_up:
        r1 = result.runners_up[0]
        gap = deltas[deltas["versus"] == t.loc[r1, "label"]]
        loses = gap[gap["contribution_gap"] < -0.005].sort_values("contribution_gap")
        sentence += (f". It beats {t.loc[r1, 'label'].lower()} (WSM {t.loc[r1, 'wsm']:.2f}) by "
                     f"{t.loc[rec, 'wsm'] - t.loc[r1, 'wsm']:.2f}")
        if len(loses):
            sentence += ", although that option is better on " + ", ".join(loses["criterion"].str.lower().head(2))
    sentence += "."
    if not result.agreement:
        sentence += " TOPSIS ranks a different option first — the choice is close; check the what-if analysis."
    return {"sentence": sentence, "strongest": strongest, "deltas": deltas,
            "notes": list(problem.notes)}
