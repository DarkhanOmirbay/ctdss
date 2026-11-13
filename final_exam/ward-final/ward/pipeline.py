"""One cognitive cycle: Perception → Attention → Memory → Reasoning → Decision-making → Action → Learning.

Each stage is a separate module whose output is the next stage's input:

    perceive(raw) → attend(perception) → remember(attention) → reason(memory) → decide(reasoning)
                  → act(decision) → learn(action)

`WardSystem.run(raw)` passes one scenario through all seven stages and returns a `CycleResult`.
`WardSystem.confirm(...)` records the human's final decision from the DSS panel (Action executes it; Learning
updates the policy when the human overrides the system). `WardSystem.feedback(...)` stores accepted/dismissed
(Memory) and updates the acceptance model (Learning).

Ward is a continuous system: before analysing a time point it "catches up" on every earlier logged meal it has
not processed yet, running the same seven stages silently (no files), like a device syncing missed data —
including any note, photo or voice note the person logged with that meal.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field

import pandas as pd

from . import config, dss
from .action import ActionContext, ActionResult, act
from .attention import attend
from .data import GlucoseReplay, Persona, load_cgmacros, load_persona
from .decision import decide
from .learning import learn, learn_from_choice, learn_from_feedback, load_state
from .memory import LongTermMemory, MemoryStore, ShortTermMemory, remember
from .perception import RawInput, meal_record, perceive
from .reasoning import KnowledgeBase, reason

STAGES = ["Perception", "Attention", "Memory", "Reasoning", "Decision-making", "Action", "Learning"]


def load_scenarios(path=config.SCENARIOS_JSON) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["scenarios"]


def raw_from_scenario(sc: dict) -> RawInput:
    return RawInput(analysis_time=sc["analysis_time"], meal_time=sc.get("meal_time"), text=sc.get("text"),
                    photo=sc.get("photo"), voice=sc.get("voice"), sleep_hours=sc.get("sleep_hours"),
                    scenario_id=sc["id"], title=sc.get("title", sc["id"]), source="scenario")


@dataclass
class Params:
    spike_delta: float = config.SPIKE_DELTA
    stable_delta: float = config.STABLE_DELTA
    select_threshold: float = config.SELECT_THRESHOLD


@dataclass
class CycleResult:
    raw: RawInput
    perception: object
    attention: object
    memory: object
    reasoning: object
    decision: object
    action: ActionResult
    learning: object
    timings: dict = field(default_factory=dict)
    flags: dict = field(default_factory=dict)

    def stage(self, name: str):
        return {"Perception": self.perception, "Attention": self.attention, "Memory": self.memory,
                "Reasoning": self.reasoning, "Decision-making": self.decision, "Action": self.action,
                "Learning": self.learning}[name]

    def summary(self) -> dict:
        """One line per stage — the 7-step stepper in the UI."""
        p, a, m, r, d, ac, l = (self.perception, self.attention, self.memory, self.reasoning, self.decision,
                                self.action, self.learning)
        meal = p.meal
        perc = f"glucose {p.glucose.get('current')} mg/dL {p.glucose.get('trend')}, quality {p.quality['score']}"
        if meal and meal["response"].get("complete"):
            perc += f"; {meal['meal_type']} rise {meal['response']['delta']:+.0f}"
        att = (f"focus: {a.focus['item']} ({a.focus['score']:.2f}, {a.focus['gate']})" if a.focus
               else "nothing above the threshold")
        mem = (f"{len(m.retrieved.get('meal_log', []))} meals recalled, {len(m.retrieved.get('stable_meals', []))} stable, "
               f"{len(m.retrieved.get('barriers', {}))} barrier(s); wrote {len(m.written)}"
               + ("" if m.enabled else " — MEMORY OFF"))
        rea = f"state {r.state or '—'}; {len(r.fired)} rules fired; {len(r.candidates)} alternatives"
        dec = d.decision.replace("_", " ") + (f" → proposes {d.proposal.replace('_', ' ')}" if d.proposal else "")
        act_ = f"{(ac.chosen or '—').replace('_', ' ')} by {ac.decided_by}; " + (
            f"{len(ac.files)} file(s) written" if ac.files else "record written")
        ma, mb = l.model_after, l.model_before
        if ma and (not mb or mb["n"] != ma["n"]):
            lea = (f"rise model v{ma['version']} retrained ({ma['n']} meals): error {ma['loo_mae']:.0f} vs "
                   f"{ma['baseline_mae']:.0f} mg/dL for the mean")
        else:
            lea = l.changes[0] if l.changes else "—"
        return dict(zip(STAGES, [perc, att, mem, rea, dec, act_, lea]))


class WardSystem:
    """Holds the resources shared by the stages (replay, memories, knowledge graph) and runs cycles."""

    def __init__(self, db_path=None, replay: GlucoseReplay | None = None, persona: Persona | None = None,
                 use_models: bool = False, consent_media: bool = False):
        self.replay = replay or GlucoseReplay(load_cgmacros())
        self.persona = persona or load_persona()
        self.ltm = LongTermMemory(db_path or config.MEMORY_DB)
        self.store = MemoryStore(self.ltm, ShortTermMemory(), self.persona.user_id, consent_media)
        self.kb = KnowledgeBase()
        self.use_models = use_models
        # notes, photos and voice notes the person logged with a meal (the demo recording only; an uploaded CGM
        # file has none) — catch-up includes them, as a device syncing missed data would
        self.meal_notes = {} if replay is not None else {
            pd.Timestamp(sc["meal_time"]): sc for sc in load_scenarios() if sc.get("meal_time")}
        self.ltm.upsert_profile(self.persona.to_dict(), consent_media=consent_media)

    @property
    def uid(self) -> str:
        return self.persona.user_id

    def reset(self) -> None:
        """Forget everything (long-term memory, learned parameters) and start a new session."""
        self.ltm.reset()
        self.store.stm.clear()
        self.kb = KnowledgeBase()
        self.ltm.upsert_profile(self.persona.to_dict(), consent_media=self.store.consent_media)

    # ------------------------------------------------------------------ catch-up
    def _processed(self) -> set:
        return set(self.ltm.get_param(self.uid, "processed_meals", []) or [])

    def _mark_processed(self, meal_time) -> None:
        done = self._processed() | {str(pd.Timestamp(meal_time))}
        self.ltm.set_param(self.uid, "processed_meals", sorted(done))

    def catch_up(self, until, params: Params | None = None) -> int:
        """Run silent cycles for every logged meal before `until` that Ward has not processed yet."""
        until = pd.Timestamp(until)
        done, n = self._processed(), 0
        for t, row in self.replay.meals(until=until - pd.Timedelta(minutes=1)).iterrows():
            if str(pd.Timestamp(t)) in done or not meal_record(row)["plausible"]:
                continue
            end = t + pd.Timedelta(minutes=config.POSTMEAL_MIN)
            if end > until:
                continue
            note = self.meal_notes.get(pd.Timestamp(t), {})
            raw = RawInput(analysis_time=end, meal_time=t, text=note.get("text"), photo=note.get("photo"),
                           voice=note.get("voice"), sleep_hours=note.get("sleep_hours"),
                           scenario_id=f"replay {t:%m-%d %H:%M}", title=f"replayed {row['meal_type']}",
                           source="catch-up")
            self.run(raw, params=params, silent=True, catch_up=False, monte_carlo=False)
            n += 1
        return n

    # ------------------------------------------------------------------ the cycle
    def run(self, raw: RawInput, params: Params | None = None, memory_enabled: bool = True,
            feedback_learning: bool = True, persist: bool = True, silent: bool = False, catch_up: bool = True,
            weights: dict | None = None, monte_carlo: bool = True) -> CycleResult:
        params = params or Params()
        caught = self.catch_up(raw.meal_time or raw.analysis_time, params) if (catch_up and persist) else 0
        tm = {}
        t0 = time.perf_counter()

        def tick(name):
            nonlocal t0
            now = time.perf_counter()
            tm[name] = round((now - t0) * 1000, 1)
            t0 = now

        perception = perceive(raw, self.replay, use_models=self.use_models); tick("Perception")
        attention = attend(perception, select_threshold=params.select_threshold); tick("Attention")
        memory = remember(attention, self.store, persist=persist, enabled=memory_enabled,
                          source=raw.source, stable_delta=params.stable_delta); tick("Memory")
        reasoning = reason(memory, self.kb, self.uid, params.spike_delta, params.stable_delta); tick("Reasoning")
        # learned parameters live in long-term memory: without memory Ward also has nothing learned
        from .learning import LearningState
        state = (load_state(self.ltm, self.uid, feedback_learning=feedback_learning) if memory_enabled
                 else LearningState(feedback_learning=False))
        decision = decide(reasoning, state, weights=weights, monte_carlo=monte_carlo); tick("Decision-making")
        action = act(decision, ActionContext(self.store, self.replay, self.persona), scenario_id=raw.scenario_id,
                     title=raw.title, silent=silent, persist=persist); tick("Action")
        learning = learn(action, self.store, persist=persist); tick("Learning")
        if persist and perception.meal is not None:
            self._mark_processed(perception.meal["time"])
        return CycleResult(raw=raw, perception=perception, attention=attention, memory=memory, reasoning=reasoning,
                           decision=decision, action=action, learning=learning, timings=tm,
                           flags={"caught_up": caught, "memory_enabled": memory_enabled,
                                  "feedback_learning": feedback_learning, "persist": persist, "params": params})

    def counterfactual(self, raw: RawInput, params: Params | None = None, **switches) -> CycleResult:
        """Same input, nothing written: used to show what memory or learning changes."""
        return self.run(raw, params=params, persist=False, silent=True, catch_up=False, monte_carlo=False, **switches)

    # ------------------------------------------------------------------ learning what-ifs (no writes)
    def model_versions(self) -> list[dict]:
        return self.ltm.learning_history(self.uid, "model")

    def rank_with(self, cycle: CycleResult, weights: dict | None = None, model_version: int | None = None,
                  feedback_learning: bool = True, **constraints):
        """Re-rank the same cycle with another learning state (e.g. the model as it was at an earlier version,
        or without learned feedback) — shows exactly what learning changed."""
        from .learning import RiseModel
        if cycle.decision.problem is None:
            return None
        state = load_state(self.ltm, self.uid, feedback_learning=feedback_learning)
        if model_version is not None:
            v = next((e for e in self.model_versions() if e["version"] == model_version), None)
            state.model = None if v is None else RiseModel(coef=v["coef"], intercept=0.0, n=v["n"], trained_until="",
                                                            loo_mae=v["loo_mae"], baseline_mae=v["baseline_mae"],
                                                            version=v["version"])
        problem = dss.build_problem(cycle.reasoning, state, **constraints)
        return dss.evaluate(problem, weights or state.policy_weights(), monte_carlo=False), problem

    # ------------------------------------------------------------------ the human's part
    def confirm(self, cycle: CycleResult, choice: str, weights: dict, ranking: dss.DSSResult | None = None):
        """The human's final decision. Action executes it; Learning updates the policy if it overrides Ward."""
        d = cycle.decision
        action = act(d, ActionContext(self.store, self.replay, self.persona), choice=choice, weights=weights,
                     scenario_id=cycle.raw.scenario_id, title=cycle.raw.title,
                     recommendation_id=cycle.action.recommendation_id)
        learning = None
        if d.system is not None and d.proposal and choice != d.proposal:
            result = ranking if (ranking is not None and choice in ranking.table.index) else d.system
            if choice in result.table.index and d.proposal in result.table.index:
                learning = learn_from_choice(action, self.store, dss.utilities(result, d.proposal),
                                             dss.utilities(result, choice))
        return action, learning

    def feedback(self, action: ActionResult, response: str, note: str | None = None):
        """Accepted / dismissed + free-text note: Memory stores barriers, Learning updates acceptance."""
        from .perception import parse_text
        parsed = parse_text(note or "")
        context = "after " + (action.meal_type or "this time")
        if "context:work" in parsed["barriers"]:
            context += " at work"
        self.ltm.record_feedback(action.recommendation_id, self.uid, response, note, parsed["barriers"], context=context)
        self.store.stm.log("feedback", f"{response}: {note}")
        learning = learn_from_feedback(action, self.store, response)
        learning.changes.append(f"memory: response '{response}' stored" + (
            f"; barrier(s) {', '.join(b for b in parsed['barriers'] if not b.startswith('context:'))} for '{context}'"
            if any(not b.startswith('context:') for b in parsed["barriers"]) else ""))
        return learning
