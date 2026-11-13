"""Result tables and figures for the write-up (reports/)."""
from __future__ import annotations

import json
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from . import config, evaluate  # noqa: E402

INK, MUTED, ACCENT, BASE = "#1f2933", "#7b8794", "#1b6fb5", "#c4cdd5"
FIG = config.REPORTS / "figures"


def _json_value(value):
    """Use JSON null for undefined statistics rather than emitting nonstandard NaN."""
    if isinstance(value, dict):
        return {str(k): _json_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(v) for v in value]
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def _style(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title, loc="left", fontsize=12, color=INK, fontweight="bold")
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(colors=MUTED)
    ax.grid(axis="y", color="#e4e7eb", linewidth=0.8)
    ax.set_axisbelow(True)


def _pct(g):
    return (10 ** g - 1) * 100


def age_curve(df: pd.DataFrame) -> None:
    d = df[df["growth"].notna() & (df["snapshot_year"] < min(config.TEST_YEARS))]
    a = d["age"].clip(17, 34).round()
    q = d.groupby(a)["growth"].quantile([0.25, 0.5, 0.75]).unstack()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.fill_between(q.index, _pct(q[0.25]), _pct(q[0.75]), color=ACCENT, alpha=0.15, linewidth=0, label="middle 50 % of players")
    ax.plot(q.index, _pct(q[0.5]), color=ACCENT, linewidth=2, label="median")
    ax.axhline(0, color=MUTED, linewidth=0.8)
    _style(ax, "Market value change in the next 12 months, by age", "age on 1 July", "value change, %")
    ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "age_curve.png", dpi=160); plt.close(fig)


def gap_deciles(deciles: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7, 4))
    vals = _pct(deciles["median_change_vs_age"])
    ax.bar(deciles.index, vals, color=[ACCENT if v > 0 else BASE for v in vals], width=0.7)
    ax.axhline(0, color=MUTED, linewidth=0.8)
    ax.set_xticks(deciles.index)
    _style(ax, "Relative value gap and subsequent value growth",
           "fair-value gap decile (1 = cheapest relative to output, 10 = most expensive)",
           "median change above the age curve, %")
    fig.tight_layout(); fig.savefig(FIG / "gap_deciles.png", dpi=160); plt.close(fig)


def topk(top: pd.DataFrame) -> None:
    t = top.groupby("method")[["hit_rate", "median_change"]].mean().sort_values("hit_rate")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    colors = [ACCENT if m.startswith("Moneyball") else (MUTED if m.startswith("Whole") else BASE) for m in t.index]
    ax.barh(t.index, t["hit_rate"] * 100, color=colors, height=0.6)
    for i, (h, med) in enumerate(zip(t["hit_rate"], t["median_change"])):
        ax.text(h * 100 + 1, i, f"{h:.0%}  (median {med:+.0%})", va="center", fontsize=9, color=INK)
    ax.set_xlim(0, max(t["hit_rate"]) * 100 + 25)
    _style(ax, f"Top-{config.TOP_K} affordable picks: value up ≥ {config.HIT_GROWTH:.0%} within a year",
           "hit rate, % (test years " + ", ".join(map(str, config.TEST_YEARS)) + ")", "")
    ax.grid(axis="x", color="#e4e7eb", linewidth=0.8); ax.grid(axis="y", visible=False)
    fig.tight_layout(); fig.savefig(FIG / "topk_backtest.png", dpi=160); plt.close(fig)


def calibration(scored: pd.DataFrame) -> None:
    s = scored[scored["growth"].notna()].copy()
    s["bin"] = pd.qcut(s["pred_moneyball"], 10, labels=False)
    b = s.groupby("bin").agg(pred=("pred_moneyball", "mean"), actual=("growth", "mean"), n=("growth", "size"))
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    lim = [min(b.min()[["pred", "actual"]]) * 100 - 5, max(b.max()[["pred", "actual"]]) * 100 + 5]
    ax.plot(_pct(np.array([lim[0], lim[1]]) / 100), _pct(np.array([lim[0], lim[1]]) / 100), color=BASE, linewidth=1, label="perfect calibration")
    ax.plot(_pct(b["pred"]), _pct(b["actual"]), "o-", color=ACCENT, label="Moneyball model, deciles")
    _style(ax, "Predicted vs realised change (test years)", "predicted value change, %", "realised geometric-mean change, %")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout(); fig.savefig(FIG / "calibration.png", dpi=160); plt.close(fig)


def write(df: pd.DataFrame, valid: pd.DataFrame, test: pd.DataFrame) -> dict:
    FIG.mkdir(parents=True, exist_ok=True)
    out: dict = {}
    for name, scored in [("validation", valid), ("test", test)]:
        reg = evaluate.regression_metrics(scored)
        top = evaluate.topk_backtest(scored)
        hyp = evaluate.gap_hypothesis(scored)
        out[name] = {
            "years": sorted(int(y) for y in scored["snapshot_year"].unique()),
            "sample": {"rows": int(len(scored)), "outcome_known": int(scored["growth"].notna().sum()),
                       "outcome_missing": int(scored["growth"].isna().sum()),
                       "horizon": "latest recorded valuation 121–365 days after snapshot; not a realised sale price"},
            "regression": reg.round(4).to_dict(orient="records"),
            "topk_by_year": top.round(4).to_dict(orient="records"),
            "topk_mean": top.groupby("method")[["mean_change", "median_change", "hit_rate", "hit_rate_missing_as_miss", "mean_value_eur"]].mean().round(4).reset_index().to_dict(orient="records"),
            "gap_hypothesis": {k: (float(v) if not isinstance(v, pd.DataFrame) else v.round(4).reset_index().to_dict(orient="records")) for k, v in hyp.items()},
        }
        if name == "test":
            out[name]["inference_note"] = ("P-values treat player-year rows as independent; repeated players and only two test years limit inference. "
                "Bootstrap intervals resample rows within each test year and re-rank. They are exploratory, conditional on observed years and available outcomes.")
            topk(top); gap_deciles(hyp["deciles"]); calibration(scored)
            lo, mid, hi = None, None, None
            m, lo, hi = evaluate.bootstrap_diff(scored, "pred_moneyball", "score_naive")
            out[name]["bootstrap_moneyball_minus_naive_mean_change"] = {"mean": m, "ci95": [lo, hi]}
            m, lo, hi = evaluate.bootstrap_diff(scored, "pred_moneyball", "pred_age_curve")
            out[name]["bootstrap_moneyball_minus_age_curve_mean_change"] = {"mean": m, "ci95": [lo, hi]}
    age_curve(df)
    out = _json_value(out)
    (config.REPORTS / "results.json").write_text(json.dumps(out, indent=2, allow_nan=False))
    return out


def risk_figure(cal: list[dict]) -> None:
    c = pd.DataFrame(cal)
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    x = np.arange(len(c))
    ax.bar(x - 0.18, c["predicted"] * 100, width=0.36, color=BASE, label="predicted failure rate")
    ax.bar(x + 0.18, c["observed"] * 100, width=0.36, color=ACCENT, label="observed failure rate")
    ax.set_xticks(x, [f"Q{i + 1}" for i in x])
    _style(ax, "Transfer-failure risk, test seasons 2023–2024", "risk quintile (Q5 = riskiest 20 % of transfers)",
           "transfers that failed, %")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout(); fig.savefig(FIG / "risk_calibration.png", dpi=160); plt.close(fig)


def write_risk(ev: dict) -> dict:
    FIG.mkdir(parents=True, exist_ok=True)
    out = {k: {kk: vv for kk, vv in v.items() if kk != "scored"} for k, v in ev.items()}
    risk_figure(out["test"]["calibration_quintiles"])
    out = _json_value(out)
    (config.REPORTS / "risk_results.json").write_text(json.dumps(out, indent=2, allow_nan=False))
    return out
