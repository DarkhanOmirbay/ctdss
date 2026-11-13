"""Learning (cognitive function 7): Ward improves from new data and from the person's feedback.

Stage contract:  learn(action: ActionResult, store: MemoryStore) -> LearningResult

Three things are learned and written back to long-term memory, so the next cycle behaves differently:

1. Personal glucose-rise model (model training). A ridge regression predicts this person's post-meal rise from
   carbohydrate, fibre and protein (grams), mean activity after the meal (METs) and whether it is breakfast.
   Coefficient signs are constrained by the knowledge graph (carbohydrate raises, fibre/protein/activity lower),
   so a handful of meals cannot produce a physiologically impossible effect.
   It is refitted after every cycle on all meals stored so far; its leave-one-out error is logged, so the
   improvement over time is visible. Decision uses its coefficients to estimate how much each alternative
   would lower the rise (the "expected glucose reduction" criterion).
2. Acceptance (updating weights from feedback). For every action and meal type a Beta(a, b) distribution
   says how likely the person is to accept the action. "Accepted" adds 1 to a, "dismissed" adds 1 to b.
   Its mean is the "acceptance likelihood" criterion.
3. Decision policy (updating weights from the human's choices). When the person chooses a different
   alternative than the system proposed, the policy weights move towards the criteria on which the chosen
   alternative is better, so the system's own proposal (Decision-making) adapts to the person.
"""
from __future__ import annotations

import warnings
from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd

from . import config

FEATURES = ["carbs", "fiber", "protein", "mean_mets", "is_breakfast"]
# Signs the knowledge graph allows (Reasoning): fast carbohydrate —raises_risk_of→ spike; fibre and protein
# —lowers_risk_of→ spike; activity reduces it; breakfast rises are higher (dawn effect, seen in this person's data).
SIGNS = {"carbs": 1.0, "fiber": -1.0, "protein": -1.0, "mean_mets": -1.0, "is_breakfast": 1.0}
FEATURE_LABELS = {"carbs": "carbohydrate (g)", "fiber": "fibre (g)", "protein": "protein (g)",
                  "mean_mets": "activity after meal (METs)", "is_breakfast": "breakfast (yes = 1)"}


# ----------------------------------------------------------------------------- 1. personal rise model
@dataclass
class RiseModel:
    coef: dict                 # mg/dL change in the rise per unit of each feature
    intercept: float
    n: int                     # meals it was trained on
    trained_until: str
    loo_mae: float             # leave-one-out mean absolute error (mg/dL)
    baseline_mae: float        # same error for "predict the mean rise"
    version: int = 1

    def predict(self, x: dict) -> float:
        return float(self.intercept + sum(self.coef[k] * float(x.get(k) or 0) for k in FEATURES))

    def effect(self, deltas: dict) -> float:
        """Change in the predicted rise for the given feature changes (negative = lower rise)."""
        return float(sum(self.coef[k] * v for k, v in deltas.items() if k in self.coef))

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict | None) -> "RiseModel | None":
        return None if not d else cls(**d)


def training_frame(meals: pd.DataFrame) -> pd.DataFrame:
    if meals is None or not len(meals):
        return pd.DataFrame(columns=FEATURES + ["rise", "meal_time"])
    d = meals.copy()
    d["is_breakfast"] = (d["meal_type"] == "breakfast").astype(float)
    d = d.dropna(subset=["carbs", "fiber", "protein", "mean_mets", "rise"])
    return d[FEATURES + ["rise", "meal_time"]].astype({k: float for k in FEATURES + ["rise"]})


def _ridge():
    """Standardised ridge regression whose coefficients may only point in the knowledge graph's direction."""
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(), Ridge(alpha=config.RIDGE_ALPHA, positive=True))


_SIGN = np.array([SIGNS[k] for k in FEATURES])


def fit_rise_model(meals: pd.DataFrame, version: int = 1) -> RiseModel | None:
    """Fit on all stored meals; None while fewer than MIN_MEALS_FOR_MODEL meals exist."""
    d = training_frame(meals)
    if len(d) < config.MIN_MEALS_FOR_MODEL:
        return None
    X, y = d[FEATURES].to_numpy() * _SIGN, d["rise"].to_numpy()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        errs, base = [], []
        for i in range(len(y)):                       # leave-one-out evaluation
            keep = np.arange(len(y)) != i
            m = _ridge().fit(X[keep], y[keep])
            errs.append(abs(m.predict(X[i:i + 1])[0] - y[i]))
            base.append(abs(y[keep].mean() - y[i]))
        model = _ridge().fit(X, y)
    scaler, ridge = model[0], model[-1]
    scale = np.where(scaler.scale_ > 0, scaler.scale_, 1.0)
    coef_oriented = ridge.coef_ / scale
    intercept = float(ridge.intercept_ - np.sum(scaler.mean_ * coef_oriented))
    coef = coef_oriented * _SIGN
    return RiseModel(coef={k: round(float(c), 4) for k, c in zip(FEATURES, coef)}, intercept=round(intercept, 3),
                     n=len(y), trained_until=str(pd.Timestamp(d["meal_time"].max())),
                     loo_mae=round(float(np.mean(errs)), 2), baseline_mae=round(float(np.mean(base)), 2),
                     version=version)


def one_step_curve(meals: pd.DataFrame, start: int = config.MIN_MEALS_FOR_MODEL) -> pd.DataFrame:
    """Improvement over time: predict each meal from the meals before it only (no look-ahead)."""
    d = training_frame(meals).sort_values("meal_time").reset_index(drop=True)
    rows = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for i in range(start, len(d)):
            past = d.iloc[:i]
            m = _ridge().fit(past[FEATURES].to_numpy() * _SIGN, past["rise"].to_numpy())
            pred = float(m.predict(d.loc[[i], FEATURES].to_numpy() * _SIGN)[0])
            rows.append({"meals_known": i, "meal_time": d.loc[i, "meal_time"], "actual": d.loc[i, "rise"],
                         "model": pred, "baseline": float(past["rise"].mean())})
    out = pd.DataFrame(rows)
    if len(out):
        out["model_abs_error"] = (out["model"] - out["actual"]).abs()
        out["baseline_abs_error"] = (out["baseline"] - out["actual"]).abs()
    return out


# ----------------------------------------------------------------------------- learned state
@dataclass
class LearningState:
    model: RiseModel | None = None
    beta: dict = field(default_factory=dict)            # "action|meal_type" -> [a, b]
    policy: dict = field(default_factory=lambda: dict(config.POLICY_WEIGHTS))
    feedback_learning: bool = True                      # False = counterfactual "ignore learned feedback"

    def beta_params(self, action: str, meal_type: str | None) -> tuple[float, float]:
        if not self.feedback_learning:
            return config.BETA_PRIOR
        a, b = self.beta.get(f"{action}|{meal_type}", config.BETA_PRIOR)
        return float(a), float(b)

    def acceptance(self, action: str, meal_type: str | None) -> float:
        a, b = self.beta_params(action, meal_type)
        return a / (a + b)

    def policy_weights(self) -> dict:
        return dict(self.policy) if self.feedback_learning else dict(config.POLICY_WEIGHTS)

    def snapshot(self) -> dict:
        return {"model": self.model.to_dict() if self.model else None, "beta": dict(self.beta),
                "policy": dict(self.policy)}


def load_state(ltm, user_id: str, feedback_learning: bool = True) -> LearningState:
    return LearningState(model=RiseModel.from_dict(ltm.get_param(user_id, "rise_model")),
                         beta=ltm.get_param(user_id, "acceptance_beta", {}) or {},
                         policy=ltm.get_param(user_id, "policy_weights", dict(config.POLICY_WEIGHTS)),
                         feedback_learning=feedback_learning)


# ----------------------------------------------------------------------------- the Learning stage
@dataclass
class LearningResult:
    action: object                 # upstream ActionResult (input of this stage)
    kind: str                      # "cycle" (new data) | "feedback" | "choice"
    changes: list = field(default_factory=list)
    model_before: dict | None = None
    model_after: dict | None = None
    beta_before: dict = field(default_factory=dict)
    beta_after: dict = field(default_factory=dict)
    policy_before: dict = field(default_factory=dict)
    policy_after: dict = field(default_factory=dict)


def learn(action, store, persist: bool = True) -> LearningResult:
    """After every cycle: refit the personal rise model on all stored meals (now including this one)."""
    ltm, uid = store.ltm, store.user_id
    before = load_state(ltm, uid)
    meals = ltm.meal_log(uid)
    version = (before.model.version + 1) if before.model else 1
    model = fit_rise_model(meals, version=version)
    res = LearningResult(action=action, kind="cycle", model_before=before.model.to_dict() if before.model else None,
                         model_after=model.to_dict() if model else None,
                         beta_before=dict(before.beta), beta_after=dict(before.beta),
                         policy_before=dict(before.policy), policy_after=dict(before.policy))
    if model is None:
        res.changes.append(f"{len(training_frame(meals))} meals stored — the personal model needs "
                           f"{config.MIN_MEALS_FOR_MODEL}; estimates stay generic for now")
        return res
    if before.model is None or before.model.n != model.n:
        res.changes.append(f"personal rise model v{model.version} retrained on {model.n} meals "
                           f"(was {before.model.n if before.model else 0}); leave-one-out error "
                           f"{model.loo_mae:.1f} mg/dL vs {model.baseline_mae:.1f} for the mean")
    else:
        res.changes.append(f"no new meal to learn from; model v{before.model.version} kept ({model.n} meals)")
        model = before.model
        res.model_after = model.to_dict()
    if persist:
        ltm.set_param(uid, "rise_model", model.to_dict())
        if before.model is None or before.model.n != model.n:
            ltm.log_learning(uid, "model", {"version": model.version, "n": model.n, "loo_mae": model.loo_mae,
                                            "baseline_mae": model.baseline_mae, "coef": model.coef})
    return res


def learn_from_feedback(action, store, response: str, persist: bool = True) -> LearningResult:
    """Accepted / dismissed → Beta update of the acceptance of the delivered action in this meal context."""
    ltm, uid = store.ltm, store.user_id
    state = load_state(ltm, uid)
    target = action.chosen
    meal_type = action.meal_type
    key = f"{target}|{meal_type}"
    a, b = state.beta.get(key, config.BETA_PRIOR)
    before = dict(state.beta)
    if response == "accepted":
        a += 1
    elif response == "dismissed":
        b += 1
    state.beta[key] = [a, b]
    res = LearningResult(action=action, kind="feedback", model_before=state.model.to_dict() if state.model else None,
                         model_after=state.model.to_dict() if state.model else None,
                         beta_before=before, beta_after=dict(state.beta),
                         policy_before=dict(state.policy), policy_after=dict(state.policy))
    old = before.get(key, config.BETA_PRIOR)
    res.changes.append(f"acceptance of '{target}' after {meal_type}: Beta{tuple(old)} → Beta({a:g}, {b:g}); "
                       f"likelihood {old[0] / sum(old):.2f} → {a / (a + b):.2f}")
    if persist:
        ltm.set_param(uid, "acceptance_beta", state.beta)
        ltm.log_learning(uid, "acceptance", {"key": key, "before": list(old), "after": [a, b], "response": response})
    return res


def update_policy(policy: dict, u_system: dict, u_human: dict, rate: float = config.POLICY_LEARNING_RATE) -> dict:
    """Move the weights towards the criteria on which the human's choice beats the system's proposal."""
    keys = list(policy)
    w = np.array([policy[k] for k in keys], dtype=float)
    delta = np.array([u_human[k] - u_system[k] for k in keys], dtype=float)
    w = np.clip(w + rate * delta * w.sum(), config.MIN_POLICY_WEIGHT, None)
    w = w / w.sum()
    return {k: round(float(v), 4) for k, v in zip(keys, w)}


def learn_from_choice(action, store, u_system: dict, u_human: dict, persist: bool = True) -> LearningResult:
    """Human override (Decision ≠ human choice) → policy-weight update; agreement leaves the policy unchanged."""
    ltm, uid = store.ltm, store.user_id
    state = load_state(ltm, uid)
    before = dict(state.policy)
    after = update_policy(before, u_system, u_human)
    res = LearningResult(action=action, kind="choice", beta_before=dict(state.beta), beta_after=dict(state.beta),
                         policy_before=before, policy_after=after,
                         model_before=state.model.to_dict() if state.model else None,
                         model_after=state.model.to_dict() if state.model else None)
    moved = sorted(((after[k] - before[k], k) for k in before), reverse=True)
    up = [f"{k} {before[k]:.2f}→{after[k]:.2f}" for d, k in moved if d > 0.001]
    down = [f"{k} {before[k]:.2f}→{after[k]:.2f}" for d, k in moved if d < -0.001]
    res.changes.append("policy weights updated from your choice: up " + (", ".join(up) or "none")
                       + "; down " + (", ".join(down) or "none"))
    if persist:
        ltm.set_param(uid, "policy_weights", after)
        ltm.log_learning(uid, "policy", {"before": before, "after": after})
    return res
