"""Extract the real numbers behind the slides into data.json (run from final_exam/ward-final with its venv):

    WARD_OUTPUT_DIR=/tmp/ward-deck ../ward-final/.venv/bin/python ../presentation_src/extract_data.py OUT.json
"""
import json
import sys

import pandas as pd

from ward import WardSystem, config, evaluation, load_scenarios, raw_from_scenario
from ward.learning import one_step_curve
from ward.perception import clean_glucose, meal_history

s = WardSystem(db_path=config.OUTPUT_DIR / "deck.db")
s.reset()
cycles = {}
for sc in load_scenarios():
    cycles[sc["id"]] = c = s.run(raw_from_scenario(sc), silent=True)
    if sc.get("feedback"):
        s.feedback(c.action, **sc["feedback"])

out = {}
sig = cycles["E1"].perception.signal                       # slide 2: E1 lunch, 10:45 → 13:45
win = sig.loc["2022-04-03 10:45":"2022-04-03 13:45", "glucose"].round(0)
out["e1_curve"] = {"t": [t.strftime("%H:%M") for t in win.index], "g": [None if pd.isna(v) else float(v) for v in win]}
r = cycles["E1"].perception.meal["response"]
out["e1"] = {"baseline": r["baseline"], "peak": r["peak"], "rise": r["delta"], "above180": r["minutes_above_180"],
             "mets": cycles["E1"].perception.meal["post_meal_activity"]["mean_mets"]}
rk = cycles["E4"].attention.ranking                         # slide 4: E4 attention
out["e4_attention"] = [{"item": i, "score": float(v), "gate": g} for i, v, g in zip(rk["item"], rk["score"], rk["gate"])]
sig_all = clean_glucose(s.replay.df)                        # slide 5: one-step-ahead learning curve
hist = meal_history(sig_all, s.replay.df, s.replay.meals())
hist = hist[hist["plausible"]].rename(columns={"time": "meal_time", "delta": "rise"})
cv = one_step_curve(hist)
out["curve"] = {"n": cv["meals_known"].tolist(),
                "model": cv["model_abs_error"].expanding().mean().round(1).tolist(),
                "base": cv["baseline_abs_error"].expanding().mean().round(1).tolist(),
                "model_mae": round(float(cv["model_abs_error"].mean()), 1),
                "base_mae": round(float(cv["baseline_abs_error"].mean()), 1)}
ev = evaluation.run()                                       # slides 5 and 8
out["effects"] = ev["effects"].to_dict("records")
out["agreement"] = ev["agreement"]
out["p_best_e3"] = {k: round(v, 3) for k, v in ev["p_best"].items()}
out["suite_pass"] = int(ev["suite"]["pass"].sum())
out["lecture7"] = int(ev["lecture7"]["match"].sum())
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), indent=1, default=str)
print("wrote", sys.argv[1])
