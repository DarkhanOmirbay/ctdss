"""Multi-criteria decision analysis (MCDA): the maths behind Ward's DSS element.

Pure functions on a decision matrix X (alternatives x criteria), a benefit/cost flag per criterion and a
weight vector. They are checked in tests/test_dss.py against Lecture 7's worked supplier example
(WSM, TOPSIS, AHP, consistency ratio and the 40.16 % leader-change threshold).

- WSM (weighted sum) is the main model. It uses min-max normalisation because several Ward criteria can be
  exactly 0 (extra time, risk, expected reduction of "keep routine"), where Lecture 7's ratio
  normalisation (min/x) is undefined. A constant criterion gets utility 0.5 for everyone, so it cannot change
  the ranking.
- TOPSIS (closeness to the ideal solution) is computed on the same matrix as a cross-check.
- AHP turns pairwise comparisons into weights and reports the consistency ratio.
- The sensitivity sweep varies one weight while the others keep their proportions; WSM scores are then linear
  in that weight, so leader-change thresholds are found exactly (line intersections), not by sampling.
- Monte Carlo robustness samples the uncertain criteria and reports how often each alternative ranks first.
Scores are relative preferences inside the comparison set, not probabilities of success.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

RANDOM_INDEX = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}


# ----------------------------------------------------------------------------- validation
def _matrix(x, benefit) -> tuple[np.ndarray, np.ndarray]:
    x = np.asarray(x, dtype=float)
    benefit = np.asarray(benefit)
    if x.ndim != 2 or not all(x.shape) or not np.isfinite(x).all():
        raise ValueError("decision matrix must be nonempty, two-dimensional and finite")
    if benefit.shape != (x.shape[1],) or not np.isin(benefit, [True, False]).all():
        raise ValueError("one benefit/cost flag is required for each criterion")
    return x, benefit.astype(bool)


def check_weights(w, n: int) -> np.ndarray:
    w = np.asarray(w, dtype=float)
    if w.shape != (n,) or not np.isfinite(w).all() or (w < 0).any() or not np.isclose(w.sum(), 1, atol=1e-8, rtol=0):
        raise ValueError("weights must be finite, nonnegative, and sum to one")
    return w


def normalize_weights(raw) -> np.ndarray:
    """Turn any nonnegative slider values into weights that sum to one."""
    w = np.asarray(raw, dtype=float)
    if not np.isfinite(w).all() or (w < 0).any() or w.sum() <= 0:
        raise ValueError("weights must be nonnegative with a positive total")
    return w / w.sum()


# ----------------------------------------------------------------------------- normalisation
def minmax(x, benefit) -> np.ndarray:
    """Utility in [0, 1]: best value of a criterion = 1, worst = 0; constant criterion = 0.5."""
    x, benefit = _matrix(x, benefit)
    lo, hi = x.min(axis=0), x.max(axis=0)
    span = np.where(hi > lo, hi - lo, 1.0)
    u = np.where(benefit, (x - lo) / span, (hi - x) / span)
    return np.where(hi > lo, u, 0.5)


def ratio(x, benefit) -> np.ndarray:
    """Lecture 7 normalisation: x/max for benefits, min/x for costs (needs strictly positive values)."""
    x, benefit = _matrix(x, benefit)
    if (x <= 0).any():
        raise ValueError("ratio normalisation needs strictly positive values")
    return np.where(benefit, x / x.max(axis=0), x.min(axis=0) / x)


# ----------------------------------------------------------------------------- models
def wsm(x, w, benefit, normalise=minmax) -> np.ndarray:
    x, benefit = _matrix(x, benefit)
    return normalise(x, benefit) @ check_weights(w, x.shape[1])


def contributions(x, w, benefit, normalise=minmax) -> np.ndarray:
    """w_j * u_ij for every alternative and criterion; each row sums to the WSM score."""
    x, benefit = _matrix(x, benefit)
    return normalise(x, benefit) * check_weights(w, x.shape[1])


@dataclass
class TopsisResult:
    closeness: np.ndarray
    d_plus: np.ndarray
    d_minus: np.ndarray
    ideal: np.ndarray
    anti_ideal: np.ndarray


def topsis(x, w, benefit) -> TopsisResult:
    x, benefit = _matrix(x, benefit)
    w = check_weights(w, x.shape[1])
    norm = np.linalg.norm(x, axis=0)
    v = w * x / np.where(norm > 0, norm, 1.0)
    best = np.where(benefit, v.max(axis=0), v.min(axis=0))
    worst = np.where(benefit, v.min(axis=0), v.max(axis=0))
    dp = np.linalg.norm(v - best, axis=1)
    dm = np.linalg.norm(v - worst, axis=1)
    total = dp + dm
    c = np.divide(dm, total, out=np.full(len(x), 0.5), where=total > 1e-15)
    return TopsisResult(c, dp, dm, best, worst)


def rank(scores, tolerance: float = 1e-9) -> np.ndarray:
    """Competition ranks (1 = best); ties within `tolerance` share a rank, the next rank is skipped."""
    s = np.asarray(scores, dtype=float)
    order = np.argsort(-s, kind="stable")
    ranks = np.empty(len(s), dtype=int)
    for pos, i in enumerate(order):
        if pos and abs(s[order[pos - 1]] - s[i]) <= tolerance:
            ranks[i] = ranks[order[pos - 1]]
        else:
            ranks[i] = pos + 1
    return ranks


# ----------------------------------------------------------------------------- AHP
@dataclass
class AHPResult:
    weights: np.ndarray
    lambda_max: float
    ci: float
    cr: float

    @property
    def consistent(self) -> bool:
        return self.cr <= 0.10


def ahp_matrix(judgments: dict[tuple[int, int], float], n: int) -> np.ndarray:
    """Reciprocal comparison matrix; every unordered pair must be supplied exactly once (Saaty 1/9..9)."""
    if isinstance(n, bool) or not isinstance(n, (int, np.integer)) or n not in RANDOM_INDEX:
        raise ValueError("AHP requires 1 to 10 criteria")
    m = np.ones((n, n))
    seen = set()
    for (i, j), a in judgments.items():
        if not (0 <= i < n and 0 <= j < n) or i == j:
            raise ValueError("AHP pair indices must identify two different criteria")
        pair = tuple(sorted((i, j)))
        if pair in seen:
            raise ValueError("supply each AHP pair only once")
        if not np.isfinite(a) or not (1 / 9 <= a <= 9):
            raise ValueError("AHP judgments must be on the 1/9 to 9 comparison scale")
        seen.add(pair)
        m[i, j], m[j, i] = a, 1.0 / a
    if len(seen) != n * (n - 1) // 2:
        raise ValueError("supply a judgment for every pair of criteria")
    return m


def ahp_weights(matrix) -> AHPResult:
    """Row-geometric-mean priorities, lambda_max, CI = (lambda_max - n)/(n - 1), CR = CI / RI."""
    m = np.asarray(matrix, dtype=float)
    if m.ndim != 2 or m.shape[0] != m.shape[1] or m.shape[0] not in RANDOM_INDEX:
        raise ValueError("AHP matrix must be square with 1 to 10 criteria")
    if not np.isfinite(m).all() or (m <= 0).any():
        raise ValueError("AHP comparisons must be positive finite numbers")
    if not np.allclose(m * m.T, 1.0) or not np.allclose(np.diag(m), 1.0):
        raise ValueError("AHP matrix must be reciprocal with ones on the diagonal")
    n = len(m)
    log_g = np.log(m).mean(axis=1)
    g = np.exp(log_g - log_g.max())
    w = g / g.sum()
    lam = float(np.mean((m @ w) / w))
    ci = max(0.0, (lam - n) / (n - 1)) if n > 2 else 0.0
    ri = RANDOM_INDEX[n]
    return AHPResult(w, lam, ci, ci / ri if ri else 0.0)


# ----------------------------------------------------------------------------- sensitivity
def sweep_weights(w, j: int, t: float) -> np.ndarray:
    """Weights with w_j = t and the other weights rescaled to keep their proportions (Lecture 7)."""
    w = np.asarray(w, dtype=float)
    rest = np.delete(w, j)
    rest = rest / rest.sum() if rest.sum() > 0 else np.full(len(rest), 1 / len(rest))
    return np.insert(rest * (1 - t), j, t)


def wsm_lines(x, w, benefit, j: int, normalise=minmax) -> tuple[np.ndarray, np.ndarray]:
    """WSM score of every alternative as a line a_i + b_i * t in the weight t of criterion j."""
    u = normalise(*_matrix(x, benefit))
    a = u @ sweep_weights(w, j, 0.0)
    return a, u[:, j] - a


def leader_thresholds(x, w, benefit, j: int, normalise=minmax) -> list[dict]:
    """Exact weights t in (0, 1) where the WSM leader changes, found from line intersections."""
    a, b = wsm_lines(x, w, benefit, j, normalise)
    eps = 1e-9      # lines that only meet at t = 0 or t = 1 (e.g. all options needing 0 min) are not a change
    points = sorted({0.0, 1.0} | {float((a[q] - a[p]) / (b[p] - b[q]))
                                  for p in range(len(a)) for q in range(p + 1, len(a))
                                  if abs(b[p] - b[q]) > 1e-12 and eps < (a[q] - a[p]) / (b[p] - b[q]) < 1 - eps})
    out, prev = [], None
    for lo, hi in zip(points, points[1:]):
        s = a + b * (lo + hi) / 2
        leader = int(np.argmax(s))
        if prev is not None and s[prev] >= s[leader] - 1e-12:
            leader = prev                                   # a tie is not a change of leader
        if prev is not None and leader != prev:
            out.append({"t": lo, "from": prev, "to": leader})
        prev = leader
    return out


def leader_changes(sweep: list[dict]) -> list[tuple[float, int, int]]:
    """First sampled weight after each leader switch in a sampled sweep (kept for the Lecture 7 test)."""
    return [(b["t"], a["leader"], b["leader"]) for a, b in zip(sweep, sweep[1:]) if a["leader"] != b["leader"]]


def weight_sweep(score_fn, x, w, benefit, j: int, grid=None) -> list[dict]:
    """Sampled version of the sweep for any scoring function (WSM, TOPSIS ...)."""
    x, benefit = _matrix(x, benefit)
    w = check_weights(w, x.shape[1])
    grid = np.linspace(0, 1, 101) if grid is None else np.asarray(grid, dtype=float)
    out = []
    for t in grid:
        s = score_fn(x, sweep_weights(w, j, t), benefit)
        out.append({"t": float(t), "leader": int(np.argmax(s)), "scores": s})
    return out


# ----------------------------------------------------------------------------- Monte Carlo robustness
def monte_carlo_best(sample_matrix, w, benefit, draws: int = 2000, seed: int = 7) -> np.ndarray:
    """Share of draws in which each alternative has the highest WSM score.

    `sample_matrix(rng)` returns one random decision matrix (uncertain criteria drawn from their
    distributions, Lecture 9). Ties are split equally.
    """
    rng = np.random.default_rng(seed)
    wins = None
    for _ in range(draws):
        s = wsm(sample_matrix(rng), w, benefit)
        top = np.flatnonzero(np.isclose(s, s.max(), atol=1e-12))
        if wins is None:
            wins = np.zeros(len(s))
        wins[top] += 1 / len(top)
    return wins / draws
