"""Knowledge Representation: a diabetes-lifestyle knowledge graph plus if-then rules.

Entities (typed graph nodes): Dish, Food, FoodGroup, Nutrient, GlucoseState, Symptom,
Action, Barrier, Person, Condition. Relations are labelled edges (has_component,
belongs_to, rich_in, raises_risk_of, lowers_risk_of, reduces, has_alternative,
indicates, requires, blocked_by, plus has_condition and reported for the user).

Rules run as forward chaining over facts produced by Perception, Attention and Memory.
Every fired rule is recorded, so each output comes with its explanation path.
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
    "post_meal_walk": "10–15 min walk after the meal",
    "swap_alternative": "swap the main starch for an alternative",
    "food_order": "eat protein/vegetables first, starch last",
    "reduce_starch_portion": "smaller portion of the starch",
    "water_instead_of_sugary_drink": "water instead of a sugary drink",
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


def r_hypo(kb, f):
    if f.get("low_confirmed") or ("hypoglycemia" in f.get("indicated_states", {}) and f.get("glucose_now", 999) < 80):
        f["state"] = "hypoglycemia"
        f["required"] = kb.required_actions("hypoglycemia")
        why = []
        if f.get("low_confirmed"):
            why.append(f"both sensors below 70 mg/dL for {f['low_minutes']} min")
        if "hypoglycemia" in f.get("indicated_states", {}):
            why.append(f"symptoms {', '.join(f['indicated_states']['hypoglycemia'])} —indicates→ hypoglycemia")
        return "; ".join(why)


def r_symptoms(kb, f):
    if f.get("symptoms") and not f.get("indicated_states"):
        f["indicated_states"] = kb.states_indicated_by(f["symptoms"])
        return ", ".join(f"{', '.join(v)} —indicates→ {k}" for k, v in f["indicated_states"].items())


def r_unverified_low(kb, f):
    if f.get("possible_low_single_sensor") and f.get("state") != "hypoglycemia":
        f["state"] = "unverified_low"
        f["required"] = kb.required_actions("unverified_low")
        return "primary sensor offline; only the backup sensor reads low → cannot verify"


def r_quality_gate(kb, f):
    if f.get("state") in (None, "post_meal_spike") and f.get("focus_gate") == "needs confirmation" and not f.get("quality_gate"):
        f["quality_gate"] = True
        return f"focus item confidence below {config.QUALITY_THRESHOLD} → no autonomous coaching"


def r_spike(kb, f):
    if f.get("rise") is not None and f.get("state") is None and (f["rise"] >= config.SPIKE_DELTA or f["peak"] >= config.TARGET_HIGH) and f["rise"] >= config.STABLE_DELTA:
        f["state"] = "post_meal_spike"
        return f"rise {f['rise']:+.0f} mg/dL, peak {f['peak']:.0f} mg/dL → post_meal_spike"


def r_stable(kb, f):
    if f.get("rise") is not None and f.get("state") is None and f["rise"] < config.STABLE_DELTA:
        f["state"] = "stable_response"
        return f"rise {f['rise']:+.0f} mg/dL < {config.STABLE_DELTA} → stable_response"


def r_contributors(kb, f):
    if f.get("state") == "post_meal_spike" and "contributors" not in f:
        f["contributors"] = kb.contributors(f.get("foods", []))
        f["protective"] = kb.protective(f.get("foods", []))
        if f["contributors"]:
            return "; ".join(_fmt_path(p) for p in f["contributors"].values())
        return "no fast-carbohydrate food recognised in the meal"


def r_candidates(kb, f):
    if f.get("state") == "post_meal_spike" and "candidates" not in f:
        cands = {}
        contrib = f.get("contributors", {})
        for a in kb.actions_reducing("post_meal_spike"):
            if a == "post_meal_walk":
                cands[a] = 0.9 if f.get("activity") == "sedentary" else 0.4
            elif a == "swap_alternative":
                alts = {c: kb.alternatives(c) for c in list(contrib) + f.get("foods", []) if kb.alternatives(c)}
                if alts:
                    cands[a] = 0.7
                    f["alternatives"] = alts
            elif a == "food_order" and contrib and f.get("protective"):
                cands[a] = 0.6
            elif a == "reduce_starch_portion" and contrib:
                cands[a] = 0.5
            elif a == "water_instead_of_sugary_drink" and any(
                    "sugary_drink" in kb.objects(c, "belongs_to") for c in contrib):
                cands[a] = 0.8
        f["candidates"] = cands
        return ", ".join(f"{a} (relevance {v})" for a, v in cands.items())


def r_preferences(kb, f):
    if f.get("candidates") and "preference_fit" not in f:
        fit = {}
        notes = []
        for a in f["candidates"]:
            v = 0.0
            for b in kb.blocked_by(a):
                if b in f.get("barriers", []):
                    v -= 0.6
                    notes.append(f"user reported {b} —blocks→ {a}")
            hist = f.get("action_feedback", {}).get(a, {})
            if hist.get("dismissed"):
                v -= 0.4 * hist["dismissed"]
                notes.append(f"{a} dismissed {hist['dismissed']}× before")
            if hist.get("accepted"):
                v += 0.2
                notes.append(f"{a} accepted before")
            fit[a] = round(max(v, -1.0), 2)
        f["preference_fit"] = fit
        return "; ".join(notes) if notes else "no stored preferences affect these actions"


def r_personal_evidence(kb, f):
    if f.get("alternatives") and "evidence" not in f:
        good = [m for m in f.get("similar_meals", []) + f.get("good_meals", []) if (m.get("rise") or 99) < config.STABLE_DELTA]
        for m in good:
            hits = [alt for alts in f["alternatives"].values() for alt in alts if alt in m.get("foods", [])]
            if hits:
                f["evidence"] = {"alternative": hits[0], "meal_time": m["meal_time"], "rise": m["rise"]}
                f["preference_fit"]["swap_alternative"] = round(f["preference_fit"].get("swap_alternative", 0) + 0.2, 2)
                return f"memory: {hits[0]} at {m['meal_time'][:16]} rose only {m['rise']:+.0f} mg/dL → boost swap_alternative"
        f["evidence"] = None


def r_no_action(kb, f):
    if f.get("state") == "stable_response" and "decision" not in f:
        f["decision"] = "no_action"
        return "stable response and no safety item → no coaching needed"


RULES = [
    Rule("R1", "Symptom interpretation", "user reports a symptom", "infer the glucose state it indicates (graph)", r_symptoms),
    Rule("R2", "Hypoglycemia safety", "low confirmed by both sensors, or hypo symptoms with glucose < 80",
         "state = hypoglycemia → safety alert + professional review; block coaching", r_hypo),
    Rule("R3", "Unverified low", "primary sensor offline and backup sensor reads < 70",
         "state = unverified_low → ask for a fingerstick check; no alert, no coaching", r_unverified_low),
    Rule("R4", "Confidence gate", "focus item confidence < 0.6", "no autonomous coaching; request more data", r_quality_gate),
    Rule("R5", "Post-meal spike", f"rise ≥ {config.SPIKE_DELTA} or peak ≥ {config.TARGET_HIGH} mg/dL", "state = post_meal_spike", r_spike),
    Rule("R6", "Stable response", f"rise < {config.STABLE_DELTA} mg/dL", "state = stable_response", r_stable),
    Rule("R7", "Carbohydrate attribution", "spike and meal contains a food rich in fast carbohydrate (graph path)",
         "mark that food as contributor", r_contributors),
    Rule("R8", "Candidate actions", "spike", "actions that —reduces→ post_meal_spike, relevance from context", r_candidates),
    Rule("R9", "Preference fit", "stored barrier or earlier feedback about an action", "adjust PreferenceFit(action)", r_preferences),
    Rule("R10", "Personal evidence", "an alternative food appears in a stored meal with a stable response",
         "boost the swap that worked before", r_personal_evidence),
    Rule("R11", "No action", "stable response and nothing safety-related", "decision = no_action", r_no_action),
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
                fired.append({"rule": rule.id, "name": rule.name, "because": why})
                done.add(rule.id)
                new = True
        if not new:
            break
    return fired


def rank_actions(facts: dict) -> pd.DataFrame:
    """Score(a) = Relevance(a) + PreferenceFit(a) − RiskPenalty(a)   (Assignment 2, slide 8)."""
    rows = []
    for a, rel in facts.get("candidates", {}).items():
        fit = facts.get("preference_fit", {}).get(a, 0.0)
        risk = 0.0
        if a == "post_meal_walk" and (facts.get("glucose_now") or 200) < 100 and (facts.get("roc") or 0) < -1:
            risk = 0.5  # exercising while glucose is low and falling
        rows.append({"action": a, "label": ACTION_LABELS.get(a, a), "relevance": rel, "preference_fit": fit,
                     "risk_penalty": risk, "score": round(rel + fit - risk, 2)})
    return pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True) if rows else pd.DataFrame()
