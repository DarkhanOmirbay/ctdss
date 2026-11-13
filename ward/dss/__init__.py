"""DSS element: data → models → alternatives → criteria → recommendation → decision.

    build_problem(reasoning, learning_state) -> DSSProblem    (alternatives × criteria, from the cycle)
    evaluate(problem, weights)              -> DSSResult     (ranking, recommendation, explanation, what-if)

The human sees the result in the DSS panel, can change weights, ratings and constraints, and makes the final
choice; Action then executes that choice.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .. import config
from . import mcda
from .criteria import BENEFIT, CRITERIA, KEYS, LABELS, DSSProblem, build_problem, load_actions  # noqa: F401
from .explain import explain


@dataclass
class DSSResult:
    weights: dict
    table: pd.DataFrame                 # feasible alternatives: raw values, utilities, scores, ranks
    contributions: pd.DataFrame         # w_j * u_ij (rows sum to the WSM score)
    recommended: str | None
    runners_up: list
    explanation: dict
    thresholds: dict = field(default_factory=dict)    # criterion -> [{"t", "from", "to"}]
    p_best: dict = field(default_factory=dict)        # Monte Carlo share of draws ranked first
    agreement: bool = True                             # WSM and TOPSIS agree on the top alternative
    blocked: pd.DataFrame = field(default_factory=pd.DataFrame)

    @property
    def ranking(self) -> list[str]:
        return list(self.table.sort_values("wsm_rank").index)


def weights_vector(weights: dict) -> np.ndarray:
    return mcda.normalize_weights([float(weights.get(k, 0.0)) for k in KEYS])


def evaluate(problem: DSSProblem, weights: dict, monte_carlo: bool = True, draws: int = config.MC_DRAWS) -> DSSResult:
    w = weights_vector(weights)
    wdict = {k: float(v) for k, v in zip(KEYS, w)}
    ids = problem.feasible_ids()
    blocked = problem.alternatives.loc[~problem.alternatives["feasible"], ["label", "blocked_reason"]]
    if not ids:
        return DSSResult(weights=wdict, table=pd.DataFrame(), contributions=pd.DataFrame(), recommended=None,
                         runners_up=[], explanation={"sentence": "No feasible alternative under these constraints."},
                         blocked=blocked)
    X = problem.matrix.loc[ids, KEYS].to_numpy(dtype=float)
    U = mcda.minmax(X, BENEFIT)
    contrib = pd.DataFrame(U * w, index=ids, columns=KEYS)
    wsm = contrib.sum(axis=1)
    top = mcda.topsis(X, w, BENEFIT)
    table = problem.alternatives.loc[ids, ["label"]].join(problem.matrix.loc[ids, KEYS])
    for j, k in enumerate(KEYS):
        table[f"u_{k}"] = U[:, j]
    table["wsm"] = wsm.round(4)
    table["topsis"] = np.round(top.closeness, 4)
    order = list(ids)                                      # catalogue order breaks exact ties
    table["wsm_rank"] = mcda.rank(table["wsm"].to_numpy())
    table["topsis_rank"] = mcda.rank(table["topsis"].to_numpy())
    best = sorted(ids, key=lambda a: (-table.loc[a, "wsm"], order.index(a)))
    recommended, runners = best[0], best[1:3]
    thresholds = {k: [{"t": round(x["t"], 4), "from": ids[x["from"]], "to": ids[x["to"]]}
                      for x in mcda.leader_thresholds(X, w, BENEFIT, j)]
                  for j, k in enumerate(KEYS)} if len(ids) > 1 else {}
    p_best = {}
    if monte_carlo and len(ids) > 1:
        b_idx = KEYS.index("benefit_mgdl")
        a_idx = KEYS.index("acceptance")

        def sample(rng):
            Xs = X.copy()
            for i, a in enumerate(ids):
                lo, mode, hi = problem.uncertainty[a]["benefit"]
                Xs[i, b_idx] = rng.triangular(lo, mode, hi) if hi > lo else mode
                ba, bb = problem.uncertainty[a]["beta"]
                Xs[i, a_idx] = rng.beta(ba, bb)
            return Xs

        p = mcda.monte_carlo_best(sample, w, BENEFIT, draws=draws, seed=config.RANDOM_SEED)
        p_best = {a: round(float(v), 3) for a, v in zip(ids, p)}
    res = DSSResult(weights=wdict, table=table, contributions=contrib, recommended=recommended, runners_up=runners,
                    explanation={}, thresholds=thresholds, p_best=p_best,
                    agreement=bool(table["topsis"].idxmax() == recommended), blocked=blocked)
    res.explanation = explain(res, problem)
    return res


def utilities(result: DSSResult, action: str) -> dict:
    """Normalised criterion utilities of one alternative (used by Learning's policy update)."""
    return {k: float(result.table.loc[action, f"u_{k}"]) for k in KEYS}
