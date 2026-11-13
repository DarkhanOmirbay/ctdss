"""Figures for the notebook, the web demo and the report."""
from __future__ import annotations

import textwrap

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

from . import config

C = {"navy": "#1F3A5F", "blue": "#1B7DB5", "purple": "#6A4C93", "orange": "#B45309", "green": "#2E7D32",
     "red": "#C0392B", "slate": "#5F6B7A", "grey": "#9AA5B1", "band": "#E6F2E7", "line": "#D5DBE3"}
# the same roles for a dark background (the Streamlit app in dark mode); PDF reports always use C
C_DARK = {"navy": "#8CC4F0", "blue": "#5BB0E6", "purple": "#B39DDB", "orange": "#F0A04B", "green": "#66BB6A",
          "red": "#EF6F5E", "slate": "#9AA5B1", "grey": "#7A8794", "band": "#173222", "line": "#3A4452"}
GATE_COLORS = {"pass": C["green"], "needs confirmation": C["orange"], "ignored": C["grey"]}
TYPE_COLORS = {"Dish": "#E3ECF6", "Food": "#E1F1FB", "FoodGroup": "#EFEAF6", "Nutrient": "#FDF1E3",
               "GlucoseState": "#FBE9E7", "Symptom": "#FBE9E7", "Action": "#E6F2E7", "Barrier": "#EEF0F3",
               "Person": "#EEF0F3", "Condition": "#EEF0F3"}
TYPE_COLORS_DARK = {"Dish": "#1E2F45", "Food": "#183447", "FoodGroup": "#2A2440", "Nutrient": "#3A2A17",
                    "GlucoseState": "#3D201D", "Symptom": "#3D201D", "Action": "#1B3322", "Barrier": "#262B33",
                    "Person": "#262B33", "Condition": "#262B33"}
TYPE_EDGE = {"Dish": "navy", "Food": "blue", "FoodGroup": "purple", "Nutrient": "orange", "GlucoseState": "red",
             "Symptom": "red", "Action": "green", "Barrier": "slate", "Person": "slate", "Condition": "slate"}


def palette(dark: bool = False) -> dict:
    return C_DARK if dark else C


def _style(ax, P=C):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=P["line"], linewidth=0.6)


def plot_glucose(perc, ax=None, title: str | None = None, dark: bool = False):
    """Replayed glucose window with sensors, target band, meal and detected episodes."""
    C = palette(dark)  # noqa: N806 — local palette for this figure
    ax = ax or plt.subplots(figsize=(9, 3.4))[1]
    s = perc.signal
    ax.axhspan(config.TARGET_LOW, config.TARGET_HIGH, color=C["band"], zorder=0, label="target 70–180")
    ax.axhline(config.TARGET_LOW, color=C["red"], lw=0.8, ls=":")
    if s["dexcom"].notna().any():
        ax.plot(s.index, s["dexcom"], color=C["navy"], lw=2, label="Dexcom (primary)")
    ax.plot(s.index, s["libre"], color=C["grey"], lw=1, ls="--", label="Libre raw")
    ax.plot(s.index, s["libre_cal"], color=C["blue"], lw=1, ls=":", label="Libre calibrated")
    spans = {"low_glucose": C["red"], "possible_low_single_sensor": C["orange"], "sensor_offset_low": C["grey"],
             "sensor_conflict": C["orange"], "high_glucose": C["red"]}
    for e in perc.events:
        if e["type"] in spans:
            ax.axvspan(e["start"], e["end"] + pd.Timedelta(config.RESAMPLE), color=spans[e["type"]], alpha=0.12)
    if perc.meal:
        t0, r = perc.meal["time"], perc.meal["response"]
        ax.axvline(t0, color=C["orange"], lw=1.5)
        ax.annotate(f"{perc.meal['meal_type']} · {perc.meal['carbs']:.0f} g carbs", (t0, ax.get_ylim()[1]),
                    xytext=(4, -14), textcoords="offset points", color=C["orange"], fontsize=9)
        if r.get("complete"):
            pk = s["glucose"].loc[t0: t0 + pd.Timedelta(minutes=config.POSTMEAL_MIN)].idxmax()
            ax.annotate(f"peak {r['peak']:.0f} ({r['delta']:+.0f})", (pk, r["peak"]), xytext=(6, 6),
                        textcoords="offset points", fontsize=9, color=C["navy"])
    ax.set_ylabel("glucose (mg/dL)")
    ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=3, maxticks=6))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=8, frameon=False, ncol=4)
    ax.set_title(title or f"Replay window ending {perc.t:%Y-%m-%d %H:%M}", fontsize=11, loc="left")
    _style(ax, C)
    return ax


def plot_attention(att, ax=None, title: str = "Attention ranking"):
    r = att.ranking
    ax = ax or plt.subplots(figsize=(7, 0.45 * max(len(r), 2) + 0.8))[1]
    if r.empty:
        ax.text(0.5, 0.5, "no candidate items", ha="center", va="center"); ax.axis("off")
        return ax
    rr = r.iloc[::-1]
    ax.barh(rr["item"], rr["score"], color=[GATE_COLORS[g] for g in rr["gate"]])
    for y, (s, g) in enumerate(zip(rr["score"], rr["gate"])):
        ax.text(s + 0.01, y, f"{s:.2f} · {g}", va="center", fontsize=8)
    ax.axvline(0.4, color=C["slate"], ls="--", lw=0.8)
    ax.set_xlim(0, 1.35)
    ax.set_xlabel("importance score (selection threshold 0.4)")
    ax.set_title(title, fontsize=11, loc="left")
    _style(ax)
    return ax


def plot_score_parts(named_scores: dict, ax=None):
    """Stacked contributions of each criterion — used to compare high vs low relevance."""
    from .attention import MEAL_WEIGHTS
    ax = ax or plt.subplots(figsize=(8, 0.6 * len(named_scores) + 1))[1]
    colors = [C["red"], C["orange"], C["purple"], C["blue"], C["navy"], C["green"]]
    names = list(named_scores)[::-1]
    left = [0.0] * len(names)
    for (k, w), col in zip(MEAL_WEIGHTS.items(), colors):
        vals = [named_scores[n]["parts"][k] for n in names]
        ax.barh(names, vals, left=left, color=col, label=f"{k} (max {w})")
        left = [l + v for l, v in zip(left, vals)]
    for y, n in enumerate(names):
        ax.text(left[y] + 0.01, y, f"{named_scores[n]['score']:.2f}", va="center", fontsize=9, fontweight="bold")
    ax.set_xlim(0, 1.1)
    ax.set_xlabel("post-meal importance score")
    ax.legend(fontsize=8, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.42))
    _style(ax)
    return ax


LAYER = {"Dish": 0, "Food": 1, "FoodGroup": 2, "Nutrient": 3, "Symptom": 3, "GlucoseState": 4,
         "Action": 5, "Barrier": 6, "Person": 6, "Condition": 6}


def knowledge_subgraph(kb, foods) -> nx.DiGraph:
    """Nodes reachable from the given foods, plus states, actions, symptoms and the user."""
    keep = set()
    for f in foods:
        if f in kb.g:
            keep |= {f} | nx.descendants(kb.g, f)
    for t in ("GlucoseState", "Action", "Symptom", "Barrier", "Person", "Condition"):
        keep |= {n for n, d in kb.g.nodes(data=True) if d["type"] == t}
    for a in [n for n in keep if kb.g.nodes[n]["type"] == "Action"]:
        keep |= set(kb.g.successors(a))
    for f in list(keep):
        if kb.g.nodes[f]["type"] == "Food":
            keep |= {o for o in kb.alternatives(f)}
    return kb.g.subgraph(keep).copy()


def draw_knowledge_graph(g: nx.DiGraph, highlight_nodes=(), highlight_edges=(), ax=None, title=None,
                         dark: bool = False):
    C = palette(dark)  # noqa: N806 — local palette for this figure
    fills = TYPE_COLORS_DARK if dark else TYPE_COLORS
    ax = ax or plt.subplots(figsize=(15, 9))[1]
    layers: dict = {}
    for n, d in g.nodes(data=True):
        layers.setdefault(LAYER.get(d["type"], 6), []).append(n)
    pos = {}
    type_order = {"Person": 0, "Barrier": 1, "Condition": 2}
    for x, nodes in layers.items():
        nodes = sorted(nodes, key=lambda n: (type_order.get(g.nodes[n]["type"], 3), g.nodes[n]["type"], n))
        for i, n in enumerate(nodes):
            pos[n] = (x, -(i - (len(nodes) - 1) / 2))
    hn, he = set(highlight_nodes), set(highlight_edges)
    plain = [e for e in g.edges if e not in he]
    nx.draw_networkx_edges(g, pos, edgelist=plain, ax=ax, edge_color=C["line"], arrows=True, arrowsize=8,
                           width=0.8, connectionstyle="arc3,rad=0.04", node_size=1800)
    if he:
        nx.draw_networkx_edges(g, pos, edgelist=[e for e in g.edges if e in he], ax=ax, edge_color=C["red"],
                               width=2.2, arrows=True, arrowsize=14, connectionstyle="arc3,rad=0.04", node_size=1800)
        nx.draw_networkx_edge_labels(g, pos, edge_labels={e: g.edges[e]["relation"] for e in g.edges if e in he},
                                     font_size=7, font_color=C["red"], ax=ax, rotate=False,
                                     bbox=dict(boxstyle="round,pad=0.1", fc="#0E1117" if dark else "white", ec="none",
                                               alpha=0.85))
    for n, (x, y) in pos.items():
        t = g.nodes[n]["type"]
        ax.text(x, y, textwrap.fill(n.replace("_", " ").replace(":", ": "), 14), ha="center", va="center", fontsize=7.5,
                fontweight="bold" if n in hn else "normal",
                bbox=dict(boxstyle="round,pad=0.35", fc=fills[t],
                          ec=C["red"] if n in hn else C[TYPE_EDGE[t]], lw=2.2 if n in hn else 0.9))
    top = max(y for _, y in pos.values())
    for t, x in {"Dish": 0, "Food": 1, "Food group": 2, "Nutrient / Symptom": 3, "Glucose state": 4,
                 "Action": 5, "User / barrier": 6}.items():
        ax.text(x, top + 1.2, t, ha="center", fontsize=9, color=C["navy"], fontweight="bold")
    if title:
        ax.text(-0.4, top + 2.2, title, fontsize=12, fontweight="bold", color=C["navy"])
    ax.axis("off")
    return ax


def path_edges(path: list[str]) -> list[tuple[str, str]]:
    nodes = path[0::2]
    return list(zip(nodes[:-1], nodes[1:]))


def highlight_for(reasoning, kb, action: str | None = None) -> tuple[set, set, list]:
    """Nodes/edges of the knowledge graph that explain one Reasoning result, plus the foods to draw around."""
    f = reasoning.facts
    nodes, edges = set(), set()
    for p in f.get("contributors", {}).values():
        nodes |= set(p[0::2]); edges |= set(path_edges(p))
    state = f.get("state")
    if state:
        nodes.add(state)
    for sym in f.get("indicated_states", {}).get(state, []):
        nodes.add(sym); edges.add((sym, state))
    for act in f.get("required", []):
        nodes.add(act); edges.add((state, act))
    if action in kb.g and kb.g.has_edge(action, "post_meal_spike"):
        nodes |= {action, "post_meal_spike"}; edges.add((action, "post_meal_spike"))
    for b in f.get("barriers", {}):
        if b in kb.g:
            nodes |= {b, "post_meal_walk", f["user"]}; edges |= {("post_meal_walk", b), (f["user"], b)}
    alts = set()
    if action == "swap_alternative":
        for c, opts in f.get("alternatives", {}).items():
            for o in opts:
                if kb.g.has_edge(c, o):
                    nodes |= {c, o}; edges.add((c, o)); alts.add(o)
    foods = sorted(set(f.get("foods", [])) | alts) or ["burrito", "salad"]
    return nodes, edges, foods


def _text_block(fig, x, y, rows, width=78):
    for k, v in rows:
        fig.text(x, y, k, fontsize=10, fontweight="bold", color=C["navy"])
        lines = textwrap.wrap(str(v), width) or [""]
        for i, line in enumerate(lines):
            fig.text(x + 0.25, y - i * 0.018, line, fontsize=10)
        y -= 0.018 * len(lines) + 0.014
    return y


def export_clinician_pdf(summary: dict, perception, scenario_id: str, path) -> None:
    """One-page summary sent to the care team when a safety rule escalates (Action)."""
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.07, 0.95, "Ward 2.0 — professional review summary", fontsize=16, fontweight="bold", color=C["navy"])
    fig.text(0.07, 0.928, f"Generated by the Ward research prototype for {scenario_id} · not a medical device",
             fontsize=9, color=C["slate"])
    y = _text_block(fig, 0.07, 0.89, [(k.capitalize(), v) for k, v in summary.items()])
    ax = fig.add_axes([0.09, max(0.08, y - 0.36), 0.86, 0.3])
    plot_glucose(perception, ax=ax, title="Glucose around the event (replayed CGMacros data)")
    fig.savefig(path, format="pdf")
    plt.close(fig)


def export_report_pdf(action, path) -> None:
    """The person's report for one cycle: what Ward saw, the ranked options, the decision and why (Action)."""
    d = action.decision
    perc = d.perception
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.07, 0.955, "Ward 2.0 — your coaching report", fontsize=16, fontweight="bold", color=C["navy"])
    fig.text(0.07, 0.933, f"{action.scenario_id} · {action.title} · analysis {perc.t:%Y-%m-%d %H:%M} · "
             "research prototype, not a medical device", fontsize=9, color=C["slate"])
    rows = [("Message", action.message),
            ("Decision", f"{d.decision.replace('_', ' ')}; chosen: {(action.chosen or 'none').replace('_', ' ')} "
                         f"(decided by {action.decided_by})")]
    if d.system is not None and d.system.recommended:
        rows.append(("Why", d.system.explanation["sentence"]))
    y = _text_block(fig, 0.07, 0.895, rows, width=72)
    ax = fig.add_axes([0.09, y - 0.29, 0.86, 0.24])
    plot_glucose(perc, ax=ax, title="Glucose around the meal (replayed CGMacros data)")
    y = y - 0.37
    if d.system is not None and len(d.system.table):
        t = d.system.table.sort_values("wsm", ascending=True)
        ax2 = fig.add_axes([0.32, max(0.06, y - 0.2), 0.6, 0.2])
        colors = [C["green"] if a == action.chosen else C["grey"] for a in t.index]
        ax2.barh(t["label"], t["wsm"], color=colors)
        for yy, v in enumerate(t["wsm"]):
            ax2.text(v + 0.01, yy, f"{v:.2f}", va="center", fontsize=8)
        ax2.set_xlim(0, 1.1)
        ax2.set_title("Ranked options (WSM score; green = chosen)", fontsize=10, loc="left")
        _style(ax2)
    fig.savefig(path, format="pdf")
    plt.close(fig)
