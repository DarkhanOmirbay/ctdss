"""Decision-making (cognitive function 5): the system's own choice among alternatives.

Stage contract:  decide(reasoning: ReasoningResult, state: LearningState) -> DecisionResult

1. Safety gate first (from Reasoning's state): confirmed hypoglycaemia → safety alert and professional review;
   unverified low → fingerstick check; low-confidence focus → ask for more data. No lifestyle ranking then.
2. Otherwise Ward builds the DSS matrix (alternatives × criteria) and ranks it with the multi-criteria model
   (WSM, TOPSIS cross-check) using its *policy weights* — learned from the person's earlier choices.
   The top alternative is the system's proposal ("keep routine" → no action).
The human sees the same matrix in the DSS panel, may change weights/constraints and makes the final decision.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import dss

SAFETY = {
    "hypoglycemia": ("safety_alert_and_professional_review", "safety_alert"),
    "unverified_low": ("request_fingerstick_check", "confirmation_required"),
}


@dataclass
class DecisionResult:
    reasoning: object                     # upstream ReasoningResult (input of this stage)
    status: str                           # routine_eligible | safety_alert | confirmation_required | insufficient_data | nothing_to_decide
    decision: str                         # coaching | no_action | safety_alert_and_professional_review | request_fingerstick_check | request_more_data
    proposal: str | None                  # the system's chosen alternative
    problem: object = None                # dss.DSSProblem
    system: object = None                 # dss.DSSResult ranked with the policy weights
    policy_weights: dict = field(default_factory=dict)
    reasons: list = field(default_factory=list)
    required: list = field(default_factory=list)
    state: object = None                  # the LearningState used (model, acceptance, policy) — the DSS panel
                                          # re-ranks with exactly this state, not with what was learned afterwards

    @property
    def perception(self):
        return self.reasoning.perception


def decide(reasoning, state, weights: dict | None = None, ratings=None, allow_blocked=(), max_time=None,
           monte_carlo: bool = True) -> DecisionResult:
    f = reasoning.facts
    st = reasoning.state
    policy = weights or state.policy_weights()
    if st in SAFETY:
        decision, status = SAFETY[st]
        return DecisionResult(reasoning, status, decision, proposal=None, policy_weights=policy,
                              required=reasoning.required, state=state,
                              reasons=[f"state {st}: safety rule overrides lifestyle coaching",
                                       "required: " + ", ".join(reasoning.required)])
    if f.get("quality_gate"):
        return DecisionResult(reasoning, "insufficient_data", "request_more_data", proposal=None, policy_weights=policy,
                              state=state,
                              reasons=["focus item below the confidence threshold → ask the person to confirm first"])
    if not reasoning.candidates:
        return DecisionResult(reasoning, "nothing_to_decide", "no_action", proposal=None, policy_weights=policy,
                              state=state, reasons=["no meal response or safety item selected → nothing to decide"])
    problem = dss.build_problem(reasoning, state, ratings=ratings, allow_blocked=allow_blocked, max_time=max_time)
    result = dss.evaluate(problem, policy, monte_carlo=monte_carlo)
    proposal = result.recommended
    decision = "no_action" if proposal in (None, "keep_routine") else "coaching"
    reasons = [f"state {st}: {len(problem.feasible_ids())} feasible alternatives ranked with the policy weights",
               result.explanation["sentence"]]
    if not result.agreement:
        reasons.append("WSM and TOPSIS disagree on the top option — a close call")
    return DecisionResult(reasoning, "routine_eligible", decision, proposal=proposal, problem=problem, system=result,
                          policy_weights=policy, reasons=reasons, state=state)
