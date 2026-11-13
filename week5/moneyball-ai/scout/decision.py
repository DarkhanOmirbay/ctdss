"""Multi-criteria decision layer: constraints → Pareto filter → AHP → TOPSIS / WSM.

Pure array functions are checked against Lecture 7's worked supplier example. Scores
are relative to the eligible comparison set, not probabilities of transfer success.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

RANDOM_INDEX = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}


def _matrix(x: np.ndarray, benefit: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    x = np.asarray(x, dtype=float)
    benefit = np.asarray(benefit)
    if x.ndim != 2 or not all(x.shape) or not np.isfinite(x).all():
        raise ValueError("decision matrix must be nonempty, two-dimensional and finite")
    if benefit.shape != (x.shape[1],) or not np.isin(benefit, [True, False]).all():
        raise ValueError("one benefit/cost flag is required for each criterion")
    return x, benefit.astype(bool)


def _weights(w: np.ndarray, n: int) -> np.ndarray:
    w = np.asarray(w, dtype=float)
    if w.shape != (n,) or not np.isfinite(w).all() or (w < 0).any() or not np.isclose(w.sum(), 1, atol=1e-8, rtol=0):
        raise ValueError("weights must be finite, nonnegative, and sum to one")
    return w


@dataclass
class AHPResult:
    weights: np.ndarray
    lambda_max: float
    ci: float
    cr: float

    @property
    def consistent(self) -> bool:
        return self.cr <= 0.10


def ahp_weights(matrix: np.ndarray) -> AHPResult:
    """Row-geometric-mean priorities and consistency for a positive reciprocal matrix."""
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


def ahp_matrix(judgments: dict[tuple[int, int], float], n: int) -> np.ndarray:
    """Build a reciprocal matrix; every unordered pair must be supplied exactly once."""
    if isinstance(n, bool) or not isinstance(n, (int, np.integer)) or n not in RANDOM_INDEX:
        raise ValueError("AHP requires 1 to 10 criteria")
    m = np.ones((n, n))
    seen = set()
    for (i, j), a in judgments.items():
        if not isinstance(i, (int, np.integer)) or not isinstance(j, (int, np.integer)) or not (0 <= i < n and 0 <= j < n) or i == j:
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


def pareto_mask(x: np.ndarray, benefit: np.ndarray) -> np.ndarray:
    """Keep alternatives with no competitor at least as good everywhere and better somewhere."""
    x, benefit = _matrix(x, benefit)
    u = np.where(benefit, x, -x)
    keep = np.ones(len(u), dtype=bool)
    for i in range(len(u)):
        keep[i] = not (np.all(u >= u[i], axis=1) & np.any(u > u[i], axis=1)).any()
    return keep


def minmax(x: np.ndarray, benefit: np.ndarray) -> np.ndarray:
    x, benefit = _matrix(x, benefit)
    lo, hi = x.min(axis=0), x.max(axis=0)
    span = np.where(hi > lo, hi - lo, 1.0)
    u = np.where(benefit, (x - lo) / span, (hi - x) / span)
    return np.where(hi > lo, u, 0.5)


def ratio(x: np.ndarray, benefit: np.ndarray) -> np.ndarray:
    """Lecture 7: x/max for benefits, min/x for costs; requires strictly positive values."""
    x, benefit = _matrix(x, benefit)
    if (x <= 0).any():
        raise ValueError("ratio normalisation needs strictly positive values")
    return np.where(benefit, x / x.max(axis=0), x.min(axis=0) / x)


def wsm(x: np.ndarray, w: np.ndarray, benefit: np.ndarray, normalise=minmax) -> np.ndarray:
    x, benefit = _matrix(x, benefit)
    return normalise(x, benefit) @ _weights(w, x.shape[1])


@dataclass
class TopsisResult:
    closeness: np.ndarray
    d_plus: np.ndarray
    d_minus: np.ndarray
    ideal: np.ndarray
    anti_ideal: np.ndarray


def topsis(x: np.ndarray, w: np.ndarray, benefit: np.ndarray) -> TopsisResult:
    x, benefit = _matrix(x, benefit)
    w = _weights(w, x.shape[1])
    norm = np.linalg.norm(x, axis=0)
    v = w * x / np.where(norm > 0, norm, 1.0)
    best = np.where(benefit, v.max(axis=0), v.min(axis=0))
    worst = np.where(benefit, v.min(axis=0), v.max(axis=0))
    dp = np.linalg.norm(v - best, axis=1)
    dm = np.linalg.norm(v - worst, axis=1)
    total = dp + dm
    c = np.divide(dm, total, out=np.full(len(x), 0.5), where=total > 1e-15)
    return TopsisResult(c, dp, dm, best, worst)


def weight_sweep(score_fn, x: np.ndarray, w: np.ndarray, benefit: np.ndarray, j: int,
                 grid: np.ndarray | None = None) -> list[dict]:
    """Vary weight j over a grid; preserve other weights' proportions. Ties use first row."""
    x, benefit = _matrix(x, benefit)
    w = _weights(w, x.shape[1])
    if len(w) < 2 or not isinstance(j, (int, np.integer)) or not 0 <= j < len(w):
        raise ValueError("weight sweep requires at least two criteria and a valid criterion index")
    grid = np.linspace(0, 1, 101) if grid is None else np.asarray(grid, dtype=float)
    if grid.ndim != 1 or not len(grid) or not np.isfinite(grid).all() or (grid < 0).any() or (grid > 1).any() or (np.diff(grid) < 0).any():
        raise ValueError("sensitivity grid must be sorted finite weights between zero and one")
    rest = np.delete(w, j)
    rest = rest / rest.sum() if rest.sum() > 0 else np.full(len(rest), 1 / len(rest))
    out = []
    for t in grid:
        wt = np.insert(rest * (1 - t), j, t)
        s = score_fn(x, wt, benefit)
        out.append({"t": float(t), "leader": int(np.argmax(s)), "scores": s})
    return out


def leader_changes(sweep: list[dict]) -> list[tuple[float, int, int]]:
    """First sampled weight after each leader switch, not an exact analytical threshold."""
    return [(b["t"], a["leader"], b["leader"]) for a, b in zip(sweep, sweep[1:]) if a["leader"] != b["leader"]]
