"""Run the five demo scenarios end to end and print what each module did.

    python run_demo.py              # fresh memory, uses the image / speech models if installed
    python run_demo.py --no-models  # skip the photo and voice models (text + CGM only)
    python run_demo.py --keep-memory  # keep long-term memory from earlier runs
"""
import argparse
import textwrap
import warnings

warnings.filterwarnings("ignore")

from ward import GlucoseReplay, LongTermMemory, WardPipeline, load_cgmacros, load_persona, load_scenarios
from ward import config


def show(result) -> None:
    sc, p, a, m, k, o = (result.scenario, result.perception, result.attention, result.memory,
                         result.knowledge, result.output)
    wrap = lambda s: textwrap.fill(str(s), 100, subsequent_indent="      ")
    print(f"\n{'=' * 100}\n{sc['id']} — {sc['title']}  (analysis time {sc['analysis_time']})\n{'=' * 100}")
    inputs = [f"glucose stream (replay)"] + [f"{x}: {sc[x]}" for x in ("text", "photo", "voice") if sc.get(x)]
    print(wrap("1 INPUT       " + " | ".join(inputs)))
    perc = f"glucose {p.glucose.get('current')} mg/dL {p.glucose.get('trend')}, data quality {p.quality['score']}"
    if p.meal:
        r = p.meal["response"]
        perc += (f"; {p.meal['meal_type']} {p.meal['carbs']:.0f} g carbs, rise {r['delta']:+.0f}, peak {r['peak']:.0f}; "
                 f"foods {sorted(p.meal['foods']['foods'])} ({p.meal['foods']['confidence']} confidence)")
    if p.voice:
        perc += f"; voice → \"{p.voice['text']}\""
    if p.photo and p.photo.get("available"):
        perc += f"; photo → {p.photo['label']} {p.photo['confidence']:.2f}"
    if p.events:
        perc += "; events " + ", ".join(e["type"] for e in p.events)
    print(wrap("2 PERCEPTION  " + perc))
    sel = ", ".join(f"{s['item']} ({s['score']}, {s['gate']})" for s in a.selected) or "nothing above threshold"
    ign = ", ".join(f"{s['item']} ({s['score']})" for s in a.filtered)
    print(wrap(f"3 ATTENTION   selected: {sel}" + (f"; ignored: {ign}" if ign else "")))
    if a.focus:
        print(wrap("      why: " + "; ".join(a.focus["reasons"])))
    ret = m["retrieved"]
    mem = [f"preferences {ret['preferences'] or '{}'}", f"feedback {ret['action_feedback'] or '{}'}"]
    if "similar_meals" in ret:
        mem.append("similar meals " + ", ".join(f"{x['meal_time'][5:16]} rise {x['rise']:+.0f}" for x in ret["similar_meals"]))
    if ret.get("stable_meals"):
        mem.append("stable meals " + ", ".join(f"{x['meal_time'][5:16]} {x['foods']}" for x in ret["stable_meals"]))
    print(wrap("4 MEMORY      retrieved: " + "; ".join(mem)))
    print(wrap("      wrote: " + "; ".join(m["written"])))
    print("5 KNOWLEDGE   " + "\n              ".join(textwrap.shorten(r, 120) for r in o["explanation"]["rules"]))
    if len(k["ranking"]):
        print("      ranking: " + ", ".join(f"{r.action} {r.score}" for r in k["ranking"].itertuples()))
    print(wrap(f"6 OUTPUT      [{o['decision']}] {o['message']}"))
    if o["clinician_summary"]:
        for key, val in o["clinician_summary"].items():
            print(wrap(f"      clinician · {key}: {val}"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-models", action="store_true", help="skip image and speech models")
    ap.add_argument("--keep-memory", action="store_true", help="do not reset long-term memory")
    args = ap.parse_args()

    replay = GlucoseReplay(load_cgmacros())
    persona = load_persona()
    ltm = LongTermMemory(config.MEMORY_DB)
    if not args.keep_memory:
        ltm.reset()
    ward = WardPipeline(replay, persona, ltm, use_models=not args.no_models)
    print(f"Persona {persona.user_id}: {persona.age} {persona.sex}, {persona.condition}, HbA1c {persona.hba1c}%")
    for sc in load_scenarios():
        result = ward.run(sc)
        show(result)
        if sc.get("feedback"):
            fb = ward.feedback(result, sc["feedback"]["response"], sc["feedback"]["note"])
            print(f"      user feedback → {fb['response']}: \"{sc['feedback']['note']}\" (barriers {fb['barriers']})")
    print(f"\nLong-term memory ({config.MEMORY_DB.name}): {ltm.counts()}")
    ltm.close()


if __name__ == "__main__":
    main()
