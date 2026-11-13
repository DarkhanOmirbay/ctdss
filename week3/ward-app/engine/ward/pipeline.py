"""Integration: Input → Perception → Attention → Memory → Knowledge Representation → Output."""
from __future__ import annotations

import json
from dataclasses import dataclass, field

import pandas as pd

from . import config, knowledge as K
from .attention import AttentionResult, attend
from .data import GlucoseReplay, Persona
from .memory import LongTermMemory, ShortTermMemory
from .perception import PerceptionResult, clean_glucose, parse_text, perceive, signal_events

DISH_NAMES = {"burrito": "burrito", "burrito_bowl": "burrito bowl", "salad": "salad bowl", "tacos": "tacos",
              "quesadilla": "quesadilla", "pizza": "pizza", "sandwich": "sandwich"}
FOOD_NAMES = {"flour_tortilla": "tortilla", "white_rice": "white rice", "brown_rice": "brown rice",
              "whole_wheat_tortilla": "whole-wheat tortilla", "white_bread": "white bread",
              "whole_grain_bread": "whole-grain bread", "salad": "salad bowl", "sweet_shake": "sweet shake"}
nice = lambda c: DISH_NAMES.get(c) or FOOD_NAMES.get(c) or c.replace("_", " ")


def load_scenarios(path=config.SCENARIOS_JSON) -> list[dict]:
    with open(path) as fh:
        return json.load(fh)["scenarios"]


@dataclass
class WardResult:
    scenario: dict
    perception: PerceptionResult
    attention: AttentionResult
    memory: dict
    knowledge: dict
    output: dict
    trace: list = field(default_factory=list)


class WardPipeline:
    def __init__(self, replay: GlucoseReplay, persona: Persona, ltm: LongTermMemory,
                 stm: ShortTermMemory | None = None, kb: K.KnowledgeBase | None = None,
                 use_models: bool = True, consent_media: bool = False):
        self.replay, self.persona, self.ltm = replay, persona, ltm
        self.stm = stm or ShortTermMemory()
        self.kb = kb or K.KnowledgeBase()
        self.use_models, self.consent_media = use_models, consent_media
        self.uid = persona.user_id
        self.ltm.upsert_profile(persona.to_dict(), consent_media=consent_media)

    # ------------------------------------------------------------------ main loop
    def run(self, sc: dict) -> WardResult:
        trace = []
        path = lambda p: str(config.DATA_DIR / p) if p else None

        # 1. INPUT ---------------------------------------------------------------
        inp = {k: sc.get(k) for k in ("analysis_time", "meal_time", "text", "photo", "voice", "sleep_hours")}
        self.stm.latest_input = {k: v for k, v in inp.items() if v}
        self.stm.log("input", f"{sc['id']} at {sc['analysis_time']}")
        modalities = ", ".join(k for k in ("text", "photo", "voice") if sc.get(k)) or "glucose stream only"
        trace.append(("Input", f"replay up to {sc['analysis_time']}; {modalities}"))

        # 2. PERCEPTION ----------------------------------------------------------
        perc = perceive(self.replay, sc["analysis_time"], meal_time=sc.get("meal_time"), text=sc.get("text"),
                        photo_path=path(sc.get("photo")), voice_path=path(sc.get("voice")),
                        sleep_hours=sc.get("sleep_hours"), use_models=self.use_models)
        self.stm.observe(perc.signal)
        self.stm.intermediate = {"data_quality": perc.quality["score"], "glucose_now": perc.glucose.get("current"),
                                 "trend": perc.glucose.get("trend")}
        self.stm.log("perception", f"quality {perc.quality['score']}, {len(perc.events)} signal events")
        trace.append(("Perception", _perception_summary(perc)))

        # 3. ATTENTION -----------------------------------------------------------
        att = attend(perc)
        self.stm.selected = att.selected
        focus = att.focus
        self.stm.log("attention", f"focus = {focus['item'] if focus else 'none'}")
        trace.append(("Attention", f"focus: {focus['item']} (score {focus['score']}, {focus['gate']})"
                      if focus else "nothing important selected"))

        # 4. MEMORY --------------------------------------------------------------
        written = []
        n_hist = self.ltm.consolidate_history(self.uid, perc.history)
        if n_hist:
            written.append(f"{n_hist} earlier replayed meals consolidated into meal_events")
        meal = perc.meal
        retrieved = {"preferences": self.ltm.preferences(self.uid), "action_feedback": self.ltm.action_feedback(self.uid),
                     "last_recommendation": self.ltm.last_recommendation(self.uid)}
        if meal is not None:
            retrieved["similar_meals"] = self.ltm.similar_meals(self.uid, meal["meal_type"], meal["carbs"] or 0, meal["time"])
            retrieved["stable_meals"] = self.ltm.stable_meals(self.uid, meal["meal_type"], meal["time"])
            if meal["plausible"] and meal["response"].get("complete"):
                ev_id = self.ltm.save_meal_event(self.uid, {
                    "time": meal["time"], "meal_type": meal["meal_type"], "carbs": meal["carbs"],
                    "protein": meal["protein"], "fiber": meal["fiber"], "foods": sorted(meal["foods"]["foods"]),
                    "rise": meal["response"]["delta"], "peak": meal["response"]["peak"],
                    "activity": meal["post_meal_activity"]["level"],
                    "importance": att.meal_score["score"] if att.meal_score else None,
                    "photo_path": sc.get("photo"), "source": sc["id"]}, consent_media=self.consent_media)
                written.append(f"meal_events #{ev_id}: {meal['meal_type']} {meal['time']:%m-%d %H:%M} "
                               f"(photo path {'stored' if self.consent_media else 'NOT stored — no consent'})")
        self.stm.log("memory", f"retrieved {sum(1 for v in retrieved.values() if v)} item groups; wrote {len(written)}")
        trace.append(("Memory", "; ".join(written) or "retrieved preferences and feedback; no new meal to store"))

        # 5. KNOWLEDGE REPRESENTATION -------------------------------------------
        facts = self._facts(perc, att, retrieved)
        barriers = [k for k in retrieved["preferences"] if k.startswith("barrier:")]
        self.kb.add_user(self.uid, barriers=barriers)
        fired = K.infer(self.kb, facts)
        ranking = K.rank_actions(facts)
        trace.append(("Knowledge", ", ".join(f["rule"] for f in fired) or "no rule fired"))

        # 6. OUTPUT --------------------------------------------------------------
        decision, action = _decide(facts, ranking)
        message = self._message(decision, action, facts, perc)
        clinician = self._clinician_summary(perc, facts, att) if decision.startswith("safety") else None
        explanation = {
            "trigger": f"{focus['item']} — " + "; ".join(focus["reasons"][:2]) if focus else "no important item",
            "rules": [f"{f['rule']} {f['name']}: {f['because']}" for f in fired],
            "confidence": f"data quality {perc.quality['score']}; focus gate {focus['gate'] if focus else '-'}",
        }
        rule_ids = [f["rule"] for f in fired]
        rec_id = self.ltm.save_recommendation(self.uid, sc["id"], decision, action, message, rule_ids)
        written.append(f"recommendations #{rec_id}: {decision}" + (f" ({action})" if action else ""))
        self.stm.recommendation = {"id": rec_id, "decision": decision, "action": action}
        self.stm.log("output", f"{decision}" + (f" / {action}" if action else ""))
        trace.append(("Output", f"{decision}" + (f" → {action}" if action else "") + f" (logged as recommendation #{rec_id})"))

        return WardResult(
            scenario=sc, perception=perc, attention=att,
            memory={"stm": self.stm.snapshot(), "retrieved": retrieved, "written": written},
            knowledge={"facts": facts, "fired": fired, "ranking": ranking},
            output={"decision": decision, "action": action, "message": message, "explanation": explanation,
                    "clinician_summary": clinician, "recommendation_id": rec_id},
            trace=trace)

    def feedback(self, result: WardResult, response: str, note: str | None = None) -> dict:
        """Store the user's response; barriers found in the note become long-term preferences."""
        meal_type = result.perception.meal["meal_type"] if result.perception.meal else None
        fb = record_feedback(self.ltm, self.uid, result.output["recommendation_id"], meal_type, response, note)
        self.stm.log("feedback", f"{response}: {note}")
        return fb

    # ------------------------------------------------------------------ helpers
    def _facts(self, perc: PerceptionResult, att: AttentionResult, mem: dict) -> dict:
        f = {"user": self.uid, "glucose_now": perc.glucose.get("current"), "roc": perc.glucose.get("roc"),
             "data_quality": perc.quality["score"], "activity": perc.activity["level"]}
        focus = att.focus
        f["focus_gate"] = focus["gate"] if focus else None
        if perc.meal is not None and perc.meal["response"].get("complete"):
            r = perc.meal["response"]
            f.update(meal_type=perc.meal["meal_type"], rise=r["delta"], peak=r["peak"],
                     foods=sorted(perc.meal["foods"]["foods"]), carbs=perc.meal["carbs"])
        lows = [e for e in perc.events if e["type"] == "low_glucose"]
        if any(e["confirmed_by_second_sensor"] for e in lows):
            e = next(e for e in lows if e["confirmed_by_second_sensor"])
            f.update(low_confirmed=True, low_minutes=e["minutes"], low_min=e["min_dexcom"], low_span=(e["start"], e["end"]))
        single = [e for e in perc.events if e["type"] == "possible_low_single_sensor"]
        if single:
            f.update(possible_low_single_sensor=True, single_raw=single[-1]["min_libre_raw"],
                     single_cal=single[-1]["min_libre_calibrated"])
        symptoms = sorted(set((perc.text or {}).get("symptoms", [])) | set((perc.voice or {}).get("symptoms", [])))
        if symptoms:
            f["symptoms"] = symptoms
        f["barriers"] = [k for k in mem["preferences"] if k.startswith("barrier:")]
        f["action_feedback"] = mem["action_feedback"]
        f["similar_meals"] = mem.get("similar_meals", [])
        f["good_meals"] = mem.get("stable_meals", [])
        return f

    def _message(self, decision: str, action: str | None, f: dict, perc: PerceptionResult) -> str:
        meal = perc.meal
        if decision == "safety_alert_and_professional_review":
            return (f"Your glucose has been below 70 mg/dL for {f['low_minutes']} minutes (lowest {f['low_min']:.0f}). "
                    "Follow the low-glucose plan agreed with your care team now and recheck. "
                    "Coaching is paused and a summary has been sent for professional review.")
        if decision == "request_fingerstick_check":
            return (f"Your main sensor is offline and the backup sensor reads {f['single_raw']:.0f} mg/dL "
                    f"(about {f['single_cal']:.0f} after calibration), so Ward cannot confirm a low. "
                    "Please check with a fingerstick meter. Coaching is paused until the main sensor is back.")
        if decision == "request_more_data":
            return (f"Ward is not confident about the current data (quality {perc.quality['score']}: "
                    f"{'; '.join(perc.quality['flags'][:2]) or 'low confidence'}). Please confirm before Ward gives advice.")
        if decision == "no_action":
            return (f"Your glucose did not rise after this {meal['meal_type']} "
                    f"({meal['response']['delta']:+.0f} mg/dL). Nice choice — no change needed.") if meal else "No action needed."
        # coaching
        r = meal["response"]
        dish = next((d for d in f.get("foods", []) if d in DISH_NAMES), None)
        what = f"your {nice(dish)} {meal['meal_type']}" if dish else f"{meal['meal_type']}"
        head = f"Your glucose rose {r['delta']:+.0f} mg/dL after {what} (peak {r['peak']:.0f})."
        if action == "post_meal_walk":
            return head + f" You were mostly sitting afterwards — a 10–15 minute easy walk after your next {meal['meal_type']} can help flatten this rise."
        if action == "swap_alternative":
            ev = f.get("evidence")
            contrib = [nice(c) for c in f.get("contributors", {})]
            if ev:
                when = pd.Timestamp(ev["meal_time"])
                walk_blocked = f.get("preference_fit", {}).get("post_meal_walk", 0) < 0
                lead = f" Walking after {meal['meal_type']} doesn't suit you right now, so next" if walk_blocked else " Next"
                return (head + f"{lead} time try a {nice(ev['alternative'])} instead of the {' and '.join(contrib)}: "
                        f"your {nice(ev['alternative'])} on {when.day} {when:%b} changed glucose by only {ev['rise']:+.0f} mg/dL.")
            alt = next(iter(f.get("alternatives", {}).items()), (None, []))
            return head + f" Next time, try {nice(alt[1][0])} instead of {nice(alt[0])}."
        if action == "food_order":
            prot = ", ".join(nice(p) for p in f.get("protective", [])[:2])
            return head + f" Next time, eat the {prot} first and the {', '.join(nice(c) for c in f.get('contributors', {}))} last."
        if action == "reduce_starch_portion":
            return head + f" Next time, try a smaller portion of {', '.join(nice(c) for c in f.get('contributors', {}))}."
        return head

    def _clinician_summary(self, perc: PerceptionResult, f: dict, att: AttentionResult) -> dict:
        t = perc.t
        sig_all = clean_glucose(self.replay.until(t))
        earlier = [e for e in signal_events(sig_all) if e["type"] == "low_glucose" and e["confirmed_by_second_sensor"]
                   and e["end"] < f["low_span"][0]]
        last_meal = self.replay.meals(until=t).iloc[-1]
        p = self.persona
        return {
            "patient": f"{p.user_id} ({p.age} {p.sex}, {p.condition}, HbA1c {p.hba1c}%)",
            "reason for escalation": f"low glucose confirmed by both sensors: {f['low_minutes']} min below 70 mg/dL "
                                     f"(min {f['low_min']:.0f})" + (f"; symptoms: {', '.join(f['symptoms'])}" if f.get("symptoms") else ""),
            "relevant glucose interval": f"{f['low_span'][0]:%Y-%m-%d %H:%M} – {f['low_span'][1] + pd.Timedelta('5min'):%H:%M}",
            "recent meal and activity": f"last meal: {last_meal['meal_type']} at {last_meal.name:%m-%d %H:%M} "
                                        f"({last_meal['carbs']:.0f} g carbs); activity: {perc.activity['level']}",
            "detected pattern": f"{len(earlier)} earlier confirmed low(s) in this recording"
                                + (": " + "; ".join(f"{e['start']:%m-%d %H:%M} ({e['minutes']} min)" for e in earlier) if earlier else ""),
            "data quality": f"score {perc.quality['score']}; " + "; ".join(perc.quality["flags"]),
            "Ward action": "safety message shown to the user; coaching paused",
        }


def record_feedback(ltm: LongTermMemory, user_id: str, recommendation_id: int, meal_type: str | None,
                    response: str, note: str | None = None) -> dict:
    """Parse the feedback note with the NLP lexicon and store response, barriers and context."""
    parsed = parse_text(note or "")
    context = "after " + (meal_type or "this time")
    if "context:work" in parsed["barriers"]:
        context += " at work"
    ltm.record_feedback(recommendation_id, user_id, response, note, parsed["barriers"], context=context)
    return {"response": response, "barriers": parsed["barriers"], "context": context}


def _decide(f: dict, ranking: pd.DataFrame) -> tuple[str, str | None]:
    state = f.get("state")
    if state == "hypoglycemia":
        return "safety_alert_and_professional_review", "safety_alert"
    if state == "unverified_low":
        return "request_fingerstick_check", "fingerstick_check"
    if f.get("quality_gate"):
        return "request_more_data", None
    if state == "post_meal_spike" and len(ranking) and ranking.iloc[0]["score"] > 0.3:
        return "coaching", ranking.iloc[0]["action"]
    return "no_action", None


def summary_table(res: WardResult) -> pd.DataFrame:
    """The six items Assignment 3 asks for, for one scenario."""
    sc, p, a, m, k, o = res.scenario, res.perception, res.attention, res.memory, res.knowledge, res.output
    inputs = ["CGM replay (Dexcom + Libre), Fitbit HR/METs"]
    if p.meal:
        inputs.append(f"meal log: {p.meal['meal_type']}, {p.meal['carbs']:.0f} g carbs")
    for key, label in (("text", "text"), ("photo", "photo"), ("voice", "voice")):
        if sc.get(key):
            inputs.append(f"{label}: “{sc[key]}”" if key == "text" else f"{label}: {sc[key].split('/')[-1]}")
    perc = [f"glucose {p.glucose.get('current')} mg/dL {p.glucose.get('trend')}, data quality {p.quality['score']}"]
    if p.meal and p.meal["response"].get("complete"):
        r = p.meal["response"]
        perc.append(f"rise {r['delta']:+.0f} mg/dL, peak {r['peak']:.0f}, {r['minutes_above_180']} min > 180; "
                    f"activity {p.meal['post_meal_activity']['level']}")
        perc.append(f"foods: {', '.join(sorted(p.meal['foods']['foods']))} ({p.meal['foods']['confidence']} confidence)")
    if p.photo and p.photo.get("available"):
        perc.append(f"photo → {p.photo['label']} ({p.photo['confidence']:.2f})")
    if p.voice:
        perc.append(f"voice → “{p.voice['text']}”")
    if p.text and p.text.get("symptoms"):
        perc.append(f"symptoms: {', '.join(p.text['symptoms'])}")
    for e in p.events:
        if e["type"] in ("low_glucose", "possible_low_single_sensor", "sensor_offset_low", "primary_sensor_offline"):
            perc.append(f"event: {e['type']} {e['start']:%H:%M} ({e['minutes']} min)")
    att = [f"{s['item']} — score {s['score']}, {s['gate']}" for s in a.selected] or ["nothing above the 0.4 threshold"]
    if a.focus:
        att.append("why: " + "; ".join(a.focus["reasons"][:3]))
    if a.filtered:
        att.append("ignored: " + ", ".join(f"{s['item']} ({s['score']})" for s in a.filtered))
    ret = m["retrieved"]
    mem = []
    if ret.get("preferences"):
        mem.append(f"retrieved preferences {ret['preferences']}")
    if ret.get("action_feedback"):
        mem.append(f"retrieved feedback {ret['action_feedback']}")
    if ret.get("similar_meals"):
        mem.append("similar meals: " + ", ".join(f"{x['meal_time'][5:10]} {x['rise']:+.0f}" for x in ret["similar_meals"]))
    if ret.get("stable_meals"):
        mem.append("stable meals: " + ", ".join(f"{x['meal_time'][5:10]} ({', '.join(x['foods'][:3])})" for x in ret["stable_meals"]))
    mem += [f"wrote {w}" for w in m["written"]]
    kn = [f"{f['rule']} {f['name']}: {f['because']}" for f in k["fired"]]
    if len(k["ranking"]):
        kn.append("Score(a): " + ", ".join(f"{r.action} {r.score}" for r in k["ranking"].itertuples()))
    out = [f"[{o['decision']}] {o['message']}"]
    rows = [("1. Input", inputs), ("2. Perception", perc), ("3. Attention", att), ("4. Memory", mem),
            ("5. Knowledge", kn), ("6. Output", out)]
    return pd.DataFrame([(n, "\n".join(v)) for n, v in rows], columns=["step", sc["id"] + " — " + sc["title"]])


def _perception_summary(p: PerceptionResult) -> str:
    parts = [f"glucose {p.glucose.get('current')} mg/dL {p.glucose.get('trend')}", f"quality {p.quality['score']}"]
    if p.meal:
        parts.append(f"{p.meal['meal_type']} rise {p.meal['response'].get('delta'):+.0f}")
        parts.append("foods: " + ", ".join(sorted(p.meal["foods"]["foods"])))
    if p.events:
        parts.append("events: " + ", ".join(sorted({e["type"] for e in p.events})))
    return "; ".join(parts)
