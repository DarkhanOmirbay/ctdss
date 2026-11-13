"""Quality evaluation (slide 8 and the app's Results page). Everything is recomputed from the data.

1. Scenario test suite: E1–E5 must reach the expected decision (with the feedback the scenarios contain).
2. Personal rise model: one-step-ahead error (each meal predicted only from earlier meals) vs predicting the mean.
3. DSS correctness: Lecture 7's supplier example (WSM 0.9035 for D, TOPSIS 0.7100, AHP weights, CR, 40.16 %).
4. DSS robustness: agreement of WSM and TOPSIS over 1 000 random weight vectors; Monte Carlo P(best).
5. Learning and memory effects: the E3 ranking with the model as it was at E1, and without long-term memory.
6. Speed: milliseconds per stage.
"""
from __future__ import annotations

import tempfile
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from . import config, dss
from .dss import mcda
from .learning import one_step_curve
from .perception import clean_glucose, meal_history

EXPECTED = {"E1": ("coaching", "food_order"), "E2": ("no_action", "keep_routine"),
            "E3": ("coaching", "swap_alternative"), "E4": ("safety_alert_and_professional_review", None),
            "E5": ("request_fingerstick_check", None)}

SUPPLIERS = np.array([[100, 8, 5, 9], [90, 7, 4, 8], [110, 9, 6, 9], [95, 8, 3, 7]], float)
SUPPLIER_BENEFIT = np.array([False, True, False, True])


def lecture7_check() -> pd.DataFrame:
    w = np.full(4, 0.25)
    wsm = mcda.wsm(SUPPLIERS, w, SUPPLIER_BENEFIT, normalise=mcda.ratio)
    top = mcda.topsis(SUPPLIERS, w, SUPPLIER_BENEFIT).closeness
    ahp = mcda.ahp_weights(mcda.ahp_matrix({(1, 0): 3, (1, 2): 3, (1, 3): 2, (3, 0): 2, (3, 2): 2, (0, 2): 1}, 4))
    score = lambda x, ww, b: mcda.wsm(x, ww, b, normalise=mcda.ratio)
    t = mcda.leader_changes(mcda.weight_sweep(score, SUPPLIERS, w, SUPPLIER_BENEFIT, 3, np.linspace(0, 1, 10001)))[0][0]
    exact = [x for x in mcda.leader_thresholds(SUPPLIERS, w, SUPPLIER_BENEFIT, 3, normalise=mcda.ratio)][0]["t"]
    rows = [("WSM score of supplier D", 0.9035, wsm[3]), ("TOPSIS closeness of D", 0.7100, top[3]),
            ("AHP weight of quality", 0.4550, ahp.weights[1]), ("AHP consistency ratio", 0.00384, ahp.cr),
            ("Leader change D → A (reliability weight)", 0.4016, exact),
            ("same, sampled sweep (step 0.0001)", 0.4016, t)]
    out = pd.DataFrame(rows, columns=["check", "lecture", "ward"])
    out["match"] = (out["lecture"] - out["ward"]).abs() <= 1e-3
    return out


def agreement(problem, draws: int = 1000, seed: int = config.RANDOM_SEED) -> float:
    """Share of random weight vectors (uniform on the simplex) where WSM and TOPSIS pick the same winner."""
    ids = problem.feasible_ids()
    X = problem.matrix.loc[ids, dss.KEYS].to_numpy(float)
    rng = np.random.default_rng(seed)
    same = 0
    for _ in range(draws):
        w = rng.dirichlet(np.ones(len(dss.KEYS)))
        same += int(np.argmax(mcda.wsm(X, w, dss.BENEFIT)) == np.argmax(mcda.topsis(X, w, dss.BENEFIT).closeness))
    return same / draws


def run(system_factory=None) -> dict:
    """Run the full evaluation on a fresh temporary database (does not touch the app's memory)."""
    from .pipeline import WardSystem, load_scenarios, raw_from_scenario
    warnings.filterwarnings("ignore")
    tmp = Path(tempfile.mkdtemp(prefix="ward-eval-"))
    s = system_factory(tmp) if system_factory else WardSystem(db_path=tmp / "eval.db")
    rows, timings, cycles = [], [], {}
    import os
    old = os.environ.get("WARD_OUTPUT_DIR")
    for sc in load_scenarios():
        c = s.run(raw_from_scenario(sc), silent=True)
        cycles[sc["id"]] = c
        exp = EXPECTED.get(sc["id"])
        got = (c.decision.decision, c.decision.proposal)
        rows.append({"scenario": sc["id"], "title": sc["title"], "expected": f"{exp[0]} / {exp[1] or '—'}",
                     "got": f"{got[0]} / {got[1] or '—'}", "pass": exp == got,
                     "alternatives": len(c.decision.problem.feasible_ids()) if c.decision.problem else 0})
        timings.append(c.timings)
        if sc.get("feedback"):
            s.feedback(c.action, **sc["feedback"])
    if old is not None:
        os.environ["WARD_OUTPUT_DIR"] = old
    suite = pd.DataFrame(rows)

    sig = clean_glucose(s.replay.df)
    hist = meal_history(sig, s.replay.df, s.replay.meals())
    hist = hist[hist["plausible"]].rename(columns={"time": "meal_time", "delta": "rise"})
    curve = one_step_curve(hist)
    model = {"one_step_mae": round(float(curve["model_abs_error"].mean()), 1),
             "baseline_mae": round(float(curve["baseline_abs_error"].mean()), 1), "n_predictions": len(curve),
             "final": s.ltm.get_param(s.uid, "rise_model")}

    e3 = cycles["E3"]
    e1_version = next((v["version"] for v in s.model_versions() if v["n"] == len(cycles["E1"].memory.retrieved["meal_log"])), None)
    then, then_problem = s.rank_with(e3, model_version=e1_version)
    no_mem = s.counterfactual(e3.raw, memory_enabled=False)

    def row(run, recommended, problem):
        al = problem.alternatives
        walk = ("not an option" if "post_meal_walk" not in al.index else
                "allowed" if al.loc["post_meal_walk", "feasible"] else "blocked")
        plan = al.loc[recommended, "detail"] if recommended in al.index else "—"
        return {"run": run, "recommendation": recommended, "plan": plan, "walk": walk,
                "personal evidence": round(float(problem.matrix["evidence"].sum()), 2)}

    effects = pd.DataFrame([
        row(f"E3 as recorded (model v{e3.decision.state.model.version})", e3.decision.proposal, e3.decision.problem),
        row(f"E3 with the model as it was at E1 (v{e1_version})", then.recommended, then_problem),
        row("E3 without long-term memory (nothing learned)", no_mem.decision.proposal, no_mem.decision.problem),
    ])
    return {"suite": suite, "curve": curve, "model": model, "lecture7": lecture7_check(),
            "agreement": {k: round(agreement(cycles[k].decision.problem), 3) for k in ("E1", "E3")},
            "p_best": cycles["E3"].decision.system.p_best, "effects": effects,
            "timings": pd.DataFrame(timings).mean().round(1).to_dict()}
