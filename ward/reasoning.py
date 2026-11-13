"""Reasoning (cognitive function 4): logical inference over a knowledge graph with IF-THEN rules.

Stage contract:  reason(memory: MemoryResult, kb: KnowledgeBase) -> ReasoningResult

Entities (typed graph nodes): Dish, Food, FoodGroup, Nutrient, GlucoseState, Symptom,
Action, Barrier, Person, Condition. Relations are labelled edges (has_component,
belongs_to, rich_in, raises_risk_of, lowers_risk_of, reduces, has_alternative,
indicates, requires, blocked_by, plus has_condition and reported for the user).

Rules run as forward chaining over facts built from the items Attention selected and the records Memory
retrieved. Every fired rule is recorded with its reason, so each conclusion has a visible inference step.
Reasoning concludes the glucose state, the candidate actions (alternatives for the DSS), the constraints
(stored barriers), the personal evidence for each action and its safety risk.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import networkx as nx
import pandas as pd

from . import config

# ----------------------------------------------------------------------------- ontology
NODE_TYPES = {
    "Dish": ["burrito", "burrito_bowl", "salad", "tacos", "quesadilla", "pizza", "sandwich"],
    "Food": ["flour_tortilla", "white_rice", "white_bread", "pasta", "potato", "fries", "cereal",
             "brown_rice", "whole_wheat_tortilla", "whole_grain_bread", "oatmeal", "beans", "lentils",
             "chicken", "beef", "fish", "eggs", "tofu", "leafy_greens", "vegetables", "salsa", "corn",
             "cheese", "avocado", "soda", "juice", "sweet_shake", "sweets", "water"],
    "FoodGroup": ["refined_starch", "whole_grain", "legume", "protein_food", "non_starchy_vegetable",
                  "starchy_vegetable", "dairy", "healthy_fat", "sugary_drink", "added_sugar", "zero_calorie_drink"],
    "Nutrient": ["fast_carbohydrate", "carbohydrate", "fiber", "protein", "fat"],
    "GlucoseState": ["post_meal_spike", "stable_response", "hypoglycemia", "unverified_low", "hyperglycemia"],
    "Symptom": ["shakiness", "sweating", "dizziness", "confusion", "thirst", "blurred_vision", "frequent_urination"],
    "Action": ["post_meal_walk", "swap_alternative", "food_order", "reduce_starch_portion", "water_instead_of_sugary_drink",
               "safety_alert", "professional_review", "fingerstick_check"],
    "Barrier": ["barrier:walking"],
    "Condition": ["type_2_diabetes"],
}

TRIPLES = [
    # dishes and their components
    *[("burrito", "has_component", f) for f in ("flour_tortilla", "white_rice", "beans", "chicken")],
    *[("burrito_bowl", "has_component", f) for f in ("white_rice", "beans", "chicken", "vegetables")],
    *[("salad", "has_component", f) for f in ("leafy_greens", "vegetables")],
    ("tacos", "has_component", "flour_tortilla"), ("quesadilla", "has_component", "flour_tortilla"),
    ("quesadilla", "has_component", "cheese"), ("pizza", "has_component", "white_bread"),
    ("pizza", "has_component", "cheese"), ("sandwich", "has_component", "white_bread"),
    # foods -> food groups
    *[(f, "belongs_to", "refined_starch") for f in ("flour_tortilla", "white_rice", "white_bread", "pasta", "potato", "fries", "cereal")],
    *[(f, "belongs_to", "whole_grain") for f in ("brown_rice", "whole_wheat_tortilla", "whole_grain_bread", "oatmeal")],
    *[(f, "belongs_to", "legume") for f in ("beans", "lentils")],
    *[(f, "belongs_to", "protein_food") for f in ("chicken", "beef", "fish", "eggs", "tofu")],
    *[(f, "belongs_to", "non_starchy_vegetable") for f in ("leafy_greens", "vegetables", "salsa")],
    ("corn", "belongs_to", "starchy_vegetable"), ("cheese", "belongs_to", "dairy"), ("avocado", "belongs_to", "healthy_fat"),
    *[(f, "belongs_to", "sugary_drink") for f in ("soda", "juice", "sweet_shake")],
    ("sweets", "belongs_to", "added_sugar"), ("water", "belongs_to", "zero_calorie_drink"),
    # food groups -> nutrients
    ("refined_starch", "rich_in", "fast_carbohydrate"), ("sugary_drink", "rich_in", "fast_carbohydrate"),
    ("added_sugar", "rich_in", "fast_carbohydrate"), ("starchy_vegetable", "rich_in", "carbohydrate"),
    ("whole_grain", "rich_in", "fiber"), ("legume", "rich_in", "fiber"), ("legume", "rich_in", "protein"),
    ("protein_food", "rich_in", "protein"), ("non_starchy_vegetable", "rich_in", "fiber"),
    ("dairy", "rich_in", "fat"), ("healthy_fat", "rich_in", "fat"),
    # nutrients -> glucose states
    ("fast_carbohydrate", "raises_risk_of", "post_meal_spike"), ("carbohydrate", "raises_risk_of", "post_meal_spike"),
    ("fiber", "lowers_risk_of", "post_meal_spike"), ("protein", "lowers_risk_of", "post_meal_spike"),
    # actions that reduce a spike, and what can block them
    *[(a, "reduces", "post_meal_spike") for a in ("post_meal_walk", "swap_alternative", "food_order",
                                                  "reduce_starch_portion", "water_instead_of_sugary_drink")],
    ("post_meal_walk", "blocked_by", "barrier:walking"),
    # healthier alternatives
    ("white_rice", "has_alternative", "brown_rice"), ("white_rice", "has_alternative", "beans"),
    ("flour_tortilla", "has_alternative", "salad"), ("flour_tortilla", "has_alternative", "whole_wheat_tortilla"),
    ("burrito", "has_alternative", "salad"), ("white_bread", "has_alternative", "whole_grain_bread"),
    ("soda", "has_alternative", "water"), ("juice", "has_alternative", "water"), ("sweet_shake", "has_alternative", "water"),
    # symptoms -> states; states -> required actions
    *[(s, "indicates", "hypoglycemia") for s in ("shakiness", "sweating", "dizziness", "confusion")],
    *[(s, "indicates", "hyperglycemia") for s in ("thirst", "blurred_vision", "frequent_urination")],
    ("hypoglycemia", "requires", "safety_alert"), ("hypoglycemia", "requires", "professional_review"),
    ("unverified_low", "requires", "fingerstick_check"), ("hyperglycemia", "requires", "professional_review"),
]

ACTION_LABELS = {
    "post_meal_walk": "easy 20-minute walk after the meal",
    "swap_alternative": "swap the main starch for an alternative",
    "food_order": "eat protein/vegetables first, starch last",
    "reduce_starch_portion": "smaller portion of the starch",
    "water_instead_of_sugary_drink": "water instead of a sugary drink",
    "keep_routine": "keep the current routine",
}


class KnowledgeBase:
    def __init__(self):
        self.g = nx.DiGraph()
        for t, nodes in NODE_TYPES.items():
            for n in nodes:
                self.g.add_node(n, type=t)
        for s, r, o in TRIPLES:
            self.g.add_edge(s, o, relation=r)

    # -- dynamic facts about the user (from memory)
    def add_user(self, user_id: str, condition: str = "type_2_diabetes", barriers=()) -> None:
        self.g.add_node(user_id, type="Person")
        self.g.add_edge(user_id, condition, relation="has_condition")
        for b in barriers:
            self.g.add_node(b, type="Barrier")
            self.g.add_edge(user_id, b, relation="reported")

    # -- queries
    def objects(self, s: str, relation: str) -> list[str]:
        return [o for o in self.g.successors(s) if self.g.edges[s, o]["relation"] == relation] if s in self.g else []

    def subjects(self, o: str, relation: str) -> list[str]:
        return [s for s in self.g.predecessors(o) if self.g.edges[s, o]["relation"] == relation] if o in self.g else []

    def expand(self, foods) -> set:
        """Q1: dishes are expanded into their components (composition query)."""
        out = set()
        for f in foods:
            comps = self.objects(f, "has_component")
            out.update(comps or [f])
        return out

    def contributors(self, foods, state: str = "post_meal_spike") -> dict:
        """Q2: which eaten foods have a path to `state` through raises_risk_of (with the path)."""
        res = {}
        for dish in foods:
            for f in (self.objects(dish, "has_component") or [dish]):
                for grp in self.objects(f, "belongs_to"):
                    for nut in self.objects(grp, "rich_in"):
                        if state in self.objects(nut, "raises_risk_of"):
                            path = ([dish, "has_component"] if f != dish else []) + [f, "belongs_to", grp, "rich_in", nut, "raises_risk_of", state]
                            res.setdefault(f, path)
        return res

    def protective(self, foods, state: str = "post_meal_spike") -> list[str]:
        """Foods in the meal whose nutrients lower the risk of `state` (fiber, protein)."""
        out = []
        for f in self.expand(foods):
            for grp in self.objects(f, "belongs_to"):
                if any(state in self.objects(n, "lowers_risk_of") for n in self.objects(grp, "rich_in")):
                    out.append(f)
        return sorted(set(out))

    def actions_reducing(self, state: str) -> list[str]:
        """Q3: candidate actions that reduce a glucose state."""
        return self.subjects(state, "reduces")

    def alternatives(self, food: str) -> list[str]:
        """Q4: healthier alternatives for a food or dish."""
        return self.objects(food, "has_alternative")

    def states_indicated_by(self, symptoms) -> dict:
        """Q5: glucose states indicated by reported symptoms."""
        out: dict = {}
        for s in symptoms:
            for st in self.objects(s, "indicates"):
                out.setdefault(st, []).append(s)
        return out

    def required_actions(self, state: str) -> list[str]:
        return self.objects(state, "requires")

    def blocked_by(self, action: str) -> list[str]:
        return self.objects(action, "blocked_by")

    def triples(self) -> pd.DataFrame:
        return pd.DataFrame([(s, d["relation"], o, self.g.nodes[s]["type"], self.g.nodes[o]["type"])
                             for s, o, d in self.g.edges(data=True)],
                            columns=["subject", "relation", "object", "subject_type", "object_type"])

    def entity_table(self) -> pd.DataFrame:
        rows = [(t, len(ns), ", ".join(ns[:6]) + (" …" if len(ns) > 6 else "")) for t, ns in NODE_TYPES.items()]
        return pd.DataFrame(rows, columns=["entity type", "count", "examples"])


# ----------------------------------------------------------------------------- rules
@dataclass
class Rule:
    id: str
    name: str
    condition: str
    conclusion: str
    fn: Callable[["KnowledgeBase", dict], str | None]


def _fmt_path(path: list[str]) -> str:
    out = path[0]
    for i in range(1, len(path), 2):
        out += f" —{path[i]}→ {path[i + 1]}"
    return out


def _nice(x: str) -> str:
    return x.replace("_", " ")


def r_symptoms(kb, f):
    if f.get("symptoms") and not f.get("indicated_states"):
        f["indicated_states"] = kb.states_indicated_by(f["symptoms"])
        return ", ".join(f"{', '.join(v)} —indicates→ {k}" for k, v in f["indicated_states"].items())


def r_hypo(kb, f):
    if f.get("low_confirmed") or ("hypoglycemia" in f.get("indicated_states", {}) and (f.get("glucose_now") or 999) < 80):
        f["state"] = "hypoglycemia"
        f["required"] = kb.required_actions("hypoglycemia")
        why = []
        if f.get("low_confirmed"):
            why.append(f"both sensors below 70 mg/dL for {f['low_minutes']} min")
        if "hypoglycemia" in f.get("indicated_states", {}):
            why.append(f"symptoms {', '.join(f['indicated_states']['hypoglycemia'])} —indicates→ hypoglycemia")
        return "; ".join(why) + " → safety alert + professional review; routine coaching blocked"


def r_unverified_low(kb, f):
    if f.get("possible_low_single_sensor") and f.get("state") != "hypoglycemia":
        f["state"] = "unverified_low"
        f["required"] = kb.required_actions("unverified_low")
        return "primary sensor offline; only the backup sensor reads low → cannot verify → fingerstick check"


def r_quality_gate(kb, f):
    if f.get("state") in (None, "post_meal_spike") and f.get("focus_gate") == "needs confirmation" and not f.get("quality_gate"):
        f["quality_gate"] = True
        return f"focus item confidence below {config.QUALITY_THRESHOLD} → no autonomous coaching; ask for more data"


def r_spike(kb, f):
    if (f.get("rise") is not None and f.get("state") is None and f.get("meal_selected")
            and (f["rise"] >= f["spike_delta"] or f["peak"] >= config.TARGET_HIGH) and f["rise"] >= f["stable_delta"]):
        f["state"] = "post_meal_spike"
        return (f"Attention selected the meal; rise {f['rise']:+.0f} mg/dL (spike ≥ {f['spike_delta']:.0f}) "
                f"or peak {f['peak']:.0f} ≥ {config.TARGET_HIGH} → post_meal_spike")


def r_stable(kb, f):
    if f.get("rise") is not None and f.get("state") is None:
        if f["rise"] < f["stable_delta"]:
            f["state"] = "stable_response"
            return f"rise {f['rise']:+.0f} mg/dL < {f['stable_delta']:.0f} → stable_response"
        if not f.get("meal_selected"):
            f["state"] = "stable_response"
            return f"Attention ignored the meal (score below its threshold) → treated as stable_response"


def r_contributors(kb, f):
    if f.get("state") in ("post_meal_spike", "stable_response") and "contributors" not in f:
        f["contributors"] = kb.contributors(f.get("foods", []))
        f["protective"] = kb.protective(f.get("foods", []))
        if f["contributors"]:
            return "; ".join(_fmt_path(p) for p in f["contributors"].values())
        return "no fast-carbohydrate food recognised in the meal"


def r_candidates(kb, f):
    """Alternatives for the DSS: actions that —reduces→ post_meal_spike and whose preconditions hold."""
    if f.get("state") in ("post_meal_spike", "stable_response") and "candidates" not in f:
        contrib = f.get("contributors", {})
        foods = f.get("foods", [])
        cands = {}
        for a in kb.actions_reducing("post_meal_spike"):
            if a == "post_meal_walk":
                cands[a] = f"post_meal_walk —reduces→ post_meal_spike; activity after meal: {f.get('activity')}"
            elif a == "swap_alternative":
                alts = {c: kb.alternatives(c) for c in list(contrib) + foods if kb.alternatives(c)}
                if alts:
                    f["alternatives"] = alts
                    cands[a] = "; ".join(f"{c} —has_alternative→ {', '.join(v)}" for c, v in alts.items())
            elif a == "food_order":
                if contrib and f.get("protective"):
                    cands[a] = f"meal has starch ({', '.join(contrib)}) and protein/fibre foods ({', '.join(f['protective'])})"
            elif a == "reduce_starch_portion":
                if contrib:
                    cands[a] = f"starch to reduce: {', '.join(contrib)}"
            elif a == "water_instead_of_sugary_drink":
                drinks = [c for c in contrib if "sugary_drink" in kb.objects(c, "belongs_to")]
                if drinks:
                    cands[a] = f"sugary drink in the meal: {', '.join(drinks)}"
        cands["keep_routine"] = "status quo — kept as the baseline alternative"
        f["candidates"] = cands
        return ", ".join(cands)


def r_barriers(kb, f):
    """Stored barriers (Memory) become constraints when they apply to this meal's context."""
    if f.get("candidates") and "blocked" not in f:
        f["blocked"] = {}
        notes = []
        for a in f["candidates"]:
            for b in kb.blocked_by(a):
                context = f.get("barriers", {}).get(b)
                if context is None:
                    continue
                applies = f.get("meal_type") is None or f["meal_type"] in context
                if applies:
                    f["blocked"][a] = f"you reported '{_nice(b.split(':', 1)[1])}' {context}"
                    notes.append(f"user {f['user']} —reported→ {b} ({context}); {a} —blocked_by→ {b} → constraint")
                else:
                    notes.append(f"{b} stored for '{context}', does not apply to {f.get('meal_type')}")
        hist = f.get("action_feedback", {})
        for a, h in hist.items():
            if a in f["candidates"]:
                notes.append(f"history: {a} " + ", ".join(f"{k} {v}×" for k, v in h.items()))
        return "; ".join(notes) if notes else "no stored barrier or feedback applies to these actions"


def _stable(df, f):
    return df[(df["meal_type"] == f.get("meal_type")) & (df["rise"] < f["stable_delta"])] if len(df) else df


def r_evidence(kb, f):
    """Personal evidence from long-term memory: earlier meals of the same type where the action's change
    happened and glucose stayed stable. A meal followed by activity counts half for non-walking actions,
    because the activity may explain the flat response (confounding)."""
    if f.get("candidates") and "evidence" not in f:
        log = f.get("meal_log")
        stable = _stable(log, f) if log is not None else None
        carbs = f.get("carbs") or 0
        active = lambda df: df["mean_mets"].fillna(0) >= config.ACTIVE_AFTER_MEAL_METS
        ev = {}
        for a in f["candidates"]:
            if stable is None or not len(stable):
                ev[a] = {"n": 0, "score": 0.0, "examples": []}
                continue
            if a == "post_meal_walk":
                rows, weight = stable[active(stable)], None
            elif a == "swap_alternative":
                alts = {x for v in f.get("alternatives", {}).values() for x in v}
                rows, weight = stable[stable["foods"].apply(lambda fs: bool(alts & set(fs or [])))], 0.5
            elif a == "reduce_starch_portion":
                rows, weight = stable[stable["carbs"].fillna(999) <= (1 - config.PORTION_CUT) * carbs], 0.5
            elif a == "water_instead_of_sugary_drink":
                rows, weight = stable[stable["foods"].apply(lambda fs: "water" in (fs or []))], 0.5
            elif a == "keep_routine":
                rows = stable[((stable["carbs"].fillna(-999) - carbs).abs() <= 25) & ~active(stable)]
                weight = None
            else:  # food order is never recorded in the meal log
                rows, weight = stable.iloc[0:0], None
            w = [1.0 if weight is None or not is_active else weight for is_active in active(rows)]
            ev[a] = {"n": len(rows), "score": round(min(1.0, sum(w) / 2), 2),
                     "examples": [f"{pd.Timestamp(r.meal_time):%d %b %H:%M} {r.meal_type} {r.rise:+.0f} mg/dL"
                                  + (" (also active afterwards)" if a != "post_meal_walk" and (r.mean_mets or 0)
                                     >= config.ACTIVE_AFTER_MEAL_METS else "")
                                  for r in rows.tail(3).itertuples()]}
        f["evidence"] = ev
        found = [f"{a}: {e['n']} stable meal(s), score {e['score']:.2f}" for a, e in ev.items() if e["n"]]
        return "memory → " + ("; ".join(found) if found else "no earlier stable meal supports any action yet")


def r_walk_risk(kb, f):
    if f.get("candidates") and "risk" not in f:
        f["risk"] = {a: 0.0 for a in f["candidates"]}
        g, roc = f.get("glucose_now"), f.get("roc")
        if "post_meal_walk" in f["candidates"] and g is not None and roc is not None and g < 100 and roc < -1:
            f["risk"]["post_meal_walk"] = 0.6
            return f"glucose {g:.0f} mg/dL and falling ({roc:+.1f}/min) → exercising now carries a hypoglycaemia risk"
        return "no safety risk found for the candidate actions (glucose not low and falling)"


def r_no_action(kb, f):
    if f.get("state") == "stable_response" and "expect_no_change" not in f:
        f["expect_no_change"] = True
        return "stable response and no safety item → keeping the routine is expected to be enough"


RULES = [
    Rule("R1", "Symptom interpretation", "user reports a symptom (selected by Attention)",
         "infer the glucose state it indicates (graph)", r_symptoms),
    Rule("R2", "Hypoglycemia safety", "low confirmed by both sensors, or hypo symptoms with glucose < 80",
         "state = hypoglycemia → safety alert + professional review; block coaching", r_hypo),
    Rule("R3", "Unverified low", "primary sensor offline and backup sensor reads < 70",
         "state = unverified_low → fingerstick check; no alert, no coaching", r_unverified_low),
    Rule("R4", "Confidence gate", "focus item confidence < 0.6", "no autonomous coaching; request more data",
         r_quality_gate),
    Rule("R5", "Post-meal spike", "meal selected by Attention and rise ≥ spike threshold or peak ≥ 180 mg/dL",
         "state = post_meal_spike", r_spike),
    Rule("R6", "Stable response", "rise < stable threshold, or meal ignored by Attention", "state = stable_response",
         r_stable),
    Rule("R7", "Carbohydrate attribution", "meal contains a food rich in fast carbohydrate (graph path)",
         "mark that food as contributor; find protective foods", r_contributors),
    Rule("R8", "Candidate actions", "spike or stable meal",
         "alternatives = actions that —reduces→ post_meal_spike whose preconditions hold, plus keep routine",
         r_candidates),
    Rule("R9", "Barriers and history", "stored barrier applies to this meal's context",
         "action becomes a constraint (blocked); feedback history noted", r_barriers),
    Rule("R10", "Personal evidence", "earlier stable meals of the same type contain the action's change",
         "evidence score per action (memory)", r_evidence),
    Rule("R11", "Walking safety", "glucose < 100 mg/dL and falling", "risk for the walk", r_walk_risk),
    Rule("R12", "No change needed", "stable response and nothing safety-related", "expect keep routine", r_no_action),
]


def rules_table() -> pd.DataFrame:
    return pd.DataFrame([(r.id, r.name, "IF " + r.condition, "THEN " + r.conclusion) for r in RULES],
                        columns=["id", "rule", "condition", "conclusion"])


def infer(kb: KnowledgeBase, facts: dict, max_rounds: int = 5) -> list[dict]:
    """Forward chaining: apply rules until no rule fires; every rule fires at most once."""
    fired, done = [], set()
    for _ in range(max_rounds):
        new = False
        for rule in RULES:
            if rule.id in done:
                continue
            why = rule.fn(kb, facts)
            if why is not None:
                fired.append({"step": len(fired) + 1, "rule": rule.id, "name": rule.name, "because": why})
                done.add(rule.id)
                new = True
        if not new:
            break
    return fired


# ----------------------------------------------------------------------------- the Reasoning stage
@dataclass
class ReasoningResult:
    memory: object                          # upstream MemoryResult (input of this stage)
    facts: dict
    fired: list
    state: str | None
    candidates: dict = field(default_factory=dict)   # action -> why it applies (graph path)
    blocked: dict = field(default_factory=dict)      # action -> constraint from memory
    evidence: dict = field(default_factory=dict)     # action -> personal evidence
    risk: dict = field(default_factory=dict)         # action -> safety risk 0..1
    required: list = field(default_factory=list)     # safety actions required by the state

    @property
    def attention(self):
        return self.memory.attention

    @property
    def perception(self):
        return self.memory.attention.perception


def build_facts(memory, user_id: str, spike_delta: float = config.SPIKE_DELTA,
                stable_delta: float = config.STABLE_DELTA) -> dict:
    """Facts come only from items Attention selected plus what Memory retrieved."""
    att = memory.attention
    perc = att.perception
    ret = memory.retrieved
    f = {"user": user_id, "glucose_now": perc.glucose.get("current"), "roc": perc.glucose.get("roc"),
         "data_quality": perc.quality["score"], "activity": perc.activity["level"],
         "spike_delta": float(spike_delta), "stable_delta": float(stable_delta),
         "focus_gate": att.focus["gate"] if att.focus else None}
    selected = att.selected
    meal = perc.meal
    if meal is not None and meal["response"].get("complete"):
        r = meal["response"]
        f.update(meal_type=meal["meal_type"], rise=r["delta"], peak=r["peak"], carbs=meal["carbs"],
                 foods=sorted(meal["foods"]["foods"]), mean_mets=meal["post_meal_activity"]["mean_mets"],
                 meal_selected=any(s["category"] == "post-meal response" for s in selected))
    for s in selected:
        p = s.get("payload") or {}
        if s["category"] == "safety" and p.get("type") == "low_glucose" and p.get("confirmed_by_second_sensor"):
            f.update(low_confirmed=True, low_minutes=p["minutes"], low_min=p["min_dexcom"], low_span=(p["start"], p["end"]))
        elif p.get("type") == "possible_low_single_sensor":
            f.update(possible_low_single_sensor=True, single_raw=p["min_libre_raw"], single_cal=p["min_libre_calibrated"])
        elif s["item"] == "reported symptoms":
            f["symptoms"] = p.get("symptoms", [])
    f["barriers"] = ret.get("barriers", {})
    f["action_feedback"] = ret.get("action_feedback", {})
    f["similar_meals"] = ret.get("similar_meals", [])
    f["meal_log"] = ret.get("meal_log")
    return f


def reason(memory, kb: KnowledgeBase, user_id: str, spike_delta: float = config.SPIKE_DELTA,
           stable_delta: float = config.STABLE_DELTA) -> ReasoningResult:
    barriers = list(memory.retrieved.get("barriers", {}))
    kb.add_user(user_id, barriers=barriers)
    facts = build_facts(memory, user_id, spike_delta, stable_delta)
    fired = infer(kb, facts)
    cands = facts.get("candidates", {})
    return ReasoningResult(memory=memory, facts=facts, fired=fired, state=facts.get("state"), candidates=cands,
                           blocked=facts.get("blocked", {}), evidence=facts.get("evidence", {}),
                           risk=facts.get("risk", {}), required=facts.get("required", []))
