"""Action (cognitive function 6): the decision reaches the outside world.

Stage contract:  act(decision: DecisionResult, ctx: ActionContext, choice=None) -> ActionResult

What leaves the app in every cycle:
- the coaching message shown to the person;
- records written to long-term memory (recommendation + who decided what, with the weights used);
- a PDF report (outputs/reports/), a notification in the outbox (outputs/outbox/: .json for systems, .eml e-mail
  draft for people) and, for coaching, a calendar reminder (outputs/calendar/*.ics) for the next similar meal;
- for safety cases, an escalation e-mail draft and a one-page summary PDF for the care team.
`choice` is the human's final decision from the DSS panel; without it Ward delivers its own proposal.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.message import EmailMessage

import pandas as pd

from . import config
from .perception import clean_glucose, signal_events
from .reasoning import ACTION_LABELS


@dataclass
class ActionContext:
    store: object            # MemoryStore
    replay: object           # GlucoseReplay (clinician summary looks at earlier lows)
    persona: object


@dataclass
class ActionResult:
    decision: object                     # upstream DecisionResult (input of this stage)
    chosen: str | None
    decided_by: str                      # "system" | "human"
    message: str
    meal_type: str | None
    scenario_id: str
    title: str
    recommendation_id: int | None = None
    decision_id: int | None = None
    files: dict = field(default_factory=dict)
    notifications: list = field(default_factory=list)
    escalated: bool = False


def _slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-")[:40] or "cycle"


def _nice(x: str) -> str:
    return x.replace("_", " ")


def message_for(d, chosen: str | None) -> str:
    perc, f = d.perception, d.reasoning.facts
    meal = perc.meal
    if d.decision == "safety_alert_and_professional_review":
        return (f"Your glucose has been below 70 mg/dL for {f['low_minutes']} minutes (lowest {f['low_min']:.0f}). "
                "Follow the low-glucose plan agreed with your care team now and recheck. "
                "Coaching is paused and a summary has been sent for professional review.")
    if d.decision == "request_fingerstick_check":
        return (f"Your main sensor is offline and the backup sensor reads {f['single_raw']:.0f} mg/dL "
                f"(about {f['single_cal']:.0f} after calibration), so Ward cannot confirm a low. "
                "Please check with a fingerstick meter. Coaching is paused until the main sensor is back.")
    if d.decision == "request_more_data":
        return (f"Ward is not confident about the current data (quality {perc.quality['score']}). "
                "Please confirm the meal or the reading before Ward gives advice.")
    if meal is None or chosen is None:
        return "Nothing important to act on right now."
    r = meal["response"]
    head = f"Your glucose changed {r['delta']:+.0f} mg/dL after this {meal['meal_type']} (peak {r['peak']:.0f})."
    if chosen == "keep_routine":
        return head + " No change is needed — keep your routine."
    row = d.problem.alternatives.loc[chosen] if d.problem is not None else None
    est = float(d.problem.matrix.loc[chosen, "benefit_mgdl"]) if d.problem is not None else 0
    plan = str(row["detail"]) if row is not None else ""
    what = {"post_meal_walk": f"take an easy {config.WALK_MINUTES}-minute walk after your next {meal['meal_type']}",
            "swap_alternative": f"next time have {plan}" if plan else "next time swap the refined starch",
            "food_order": "next time eat the vegetables and protein first and the starch last",
            "reduce_starch_portion": f"next time take {plan}" if plan else "next time take a smaller starch portion",
            "water_instead_of_sugary_drink": "next time drink water instead of the sugary drink"}.get(chosen, _nice(chosen))
    return head + f" Suggested: {what}. Expected effect: about {est:.0f} mg/dL lower rise."


def clinician_summary(d, ctx: ActionContext) -> dict:
    perc, f = d.perception, d.reasoning.facts
    t = perc.t
    sig_all = clean_glucose(ctx.replay.until(t))
    earlier = [e for e in signal_events(sig_all) if e["type"] == "low_glucose" and e["confirmed_by_second_sensor"]
               and e["end"] < f["low_span"][0]]
    last = ctx.replay.meals(until=t)
    last_meal = last.iloc[-1] if len(last) else None
    p = ctx.persona
    return {
        "patient": f"{p.user_id} ({p.age} {p.sex}, {p.condition}, HbA1c {p.hba1c}%)",
        "reason for escalation": f"low glucose confirmed by both sensors: {f['low_minutes']} min below 70 mg/dL "
                                 f"(min {f['low_min']:.0f})" + (f"; symptoms: {', '.join(f['symptoms'])}" if f.get("symptoms") else ""),
        "relevant glucose interval": f"{f['low_span'][0]:%Y-%m-%d %H:%M} – {f['low_span'][1] + pd.Timedelta('5min'):%H:%M}",
        "recent meal and activity": (f"last meal: {last_meal['meal_type']} at {last_meal.name:%m-%d %H:%M} "
                                     f"({last_meal['carbs']:.0f} g carbs); " if last_meal is not None else "")
                                    + f"activity: {perc.activity['level']}",
        "detected pattern": f"{len(earlier)} earlier confirmed low(s) in this recording"
                            + (": " + "; ".join(f"{e['start']:%m-%d %H:%M} ({e['minutes']} min)" for e in earlier) if earlier else ""),
        "data quality": f"score {perc.quality['score']}; " + "; ".join(perc.quality["flags"]),
        "Ward action": "safety message shown to the user; coaching paused",
    }


def _email(to: str, subject: str, body: str) -> EmailMessage:
    m = EmailMessage()
    m["From"], m["To"], m["Subject"] = "ward@localhost", to, subject
    m["Date"] = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    m.set_content(body)
    return m


def _ics(summary: str, description: str, start: pd.Timestamp, minutes: int, uid: str) -> str:
    fmt = lambda t: t.strftime("%Y%m%dT%H%M%S")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    desc = description.replace("\n", "\\n").replace(",", "\\,").replace(";", "\\;")
    return "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Ward 2.0//coaching//EN", "BEGIN:VEVENT",
                        f"UID:{uid}@ward.local", f"DTSTAMP:{stamp}", f"DTSTART:{fmt(start)}",
                        f"DTEND:{fmt(start + pd.Timedelta(minutes=minutes))}",
                        f"SUMMARY:{summary}", f"DESCRIPTION:{desc}", "BEGIN:VALARM", "TRIGGER:-PT10M",
                        "ACTION:DISPLAY", f"DESCRIPTION:{summary}", "END:VALARM", "END:VEVENT", "END:VCALENDAR", ""])


def act(decision, ctx: ActionContext, choice: str | None = None, weights: dict | None = None,
        scenario_id: str = "custom", title: str = "", silent: bool = False, persist: bool = True,
        recommendation_id: int | None = None) -> ActionResult:
    """Deliver the decision. With `choice` (the human's final decision) the human's option is executed."""
    store = ctx.store
    ltm, uid = store.ltm, store.user_id
    d = decision
    decided_by = "human" if choice is not None else "system"
    chosen = choice if choice is not None else (d.proposal or (d.required[0] if d.required else None))
    meal = d.perception.meal
    msg = message_for(d, chosen)
    res = ActionResult(decision=d, chosen=chosen, decided_by=decided_by, message=msg,
                       meal_type=meal["meal_type"] if meal else None, scenario_id=scenario_id, title=title)
    if not persist:
        return res
    rules = [x["rule"] for x in d.reasoning.fired]
    if recommendation_id is None:
        recommendation_id = ltm.save_recommendation(uid, scenario_id, d.decision, chosen, msg, rules)
    res.recommendation_id = recommendation_id
    res.decision_id = ltm.save_decision(uid, scenario_id, recommendation_id, d.proposal,
                                        choice, decided_by, weights or d.policy_weights)
    store.stm.recommendation = {"id": recommendation_id, "decision": d.decision, "action": chosen, "by": decided_by}
    store.stm.log("action", f"{d.decision} → {chosen} ({decided_by})")
    if silent:
        return res

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    base = f"{stamp}_{_slug(scenario_id)}_{decided_by}"
    for folder in (config.REPORT_DIR, config.OUTBOX_DIR, config.CALENDAR_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    from .viz import export_clinician_pdf, export_report_pdf
    report = config.REPORT_DIR / f"{base}_report.pdf"
    export_report_pdf(res, report)
    res.files["report_pdf"] = str(report)

    payload = {"to": f"user:{uid}", "created_at": datetime.now(timezone.utc).isoformat(), "scenario": scenario_id,
               "decision": d.decision, "chosen": chosen, "decided_by": decided_by, "message": msg,
               "recommendation_id": recommendation_id, "report": report.name}
    note_json = config.OUTBOX_DIR / f"{base}_user.json"
    note_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    note_eml = config.OUTBOX_DIR / f"{base}_user.eml"
    note_eml.write_text(_email(f"{uid}@patients.ward.local", f"Ward: {d.decision.replace('_', ' ')}", msg).as_string(),
                        encoding="utf-8")
    res.files.update(outbox_json=str(note_json), outbox_eml=str(note_eml))
    res.notifications.append(f"notification to {uid} written to outbox ({note_eml.name})")

    if d.decision in ("coaching",) or (choice and choice != "keep_routine" and meal is not None):
        start = (pd.Timestamp(meal["time"]) + pd.Timedelta(days=1)) if meal else d.perception.t + pd.Timedelta(days=1)
        if chosen == "post_meal_walk":
            start += pd.Timedelta(minutes=15)
        ics = config.CALENDAR_DIR / f"{base}.ics"
        ics.write_text(_ics(f"Ward: {ACTION_LABELS.get(chosen, chosen)}", msg, start,
                            config.WALK_MINUTES if chosen == "post_meal_walk" else 15, base), encoding="utf-8")
        res.files["calendar_ics"] = str(ics)
        res.notifications.append(f"reminder for {start:%d %b %H:%M} saved as {ics.name}")

    if d.decision == "safety_alert_and_professional_review":
        summary = clinician_summary(d, ctx)
        cpdf = config.REPORT_DIR / f"{base}_clinician.pdf"
        export_clinician_pdf(summary, d.perception, scenario_id, cpdf)
        body = "\n".join(f"{k}: {v}" for k, v in summary.items())
        ceml = config.OUTBOX_DIR / f"{base}_clinician.eml"
        ceml.write_text(_email("care-team@clinic.ward.local", f"Ward escalation: {uid}", body).as_string(), encoding="utf-8")
        res.files.update(clinician_pdf=str(cpdf), clinician_eml=str(ceml))
        res.notifications.append(f"escalation to the care team written to outbox ({ceml.name})")
        res.escalated = True
    return res
