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
GATE_COLORS = {"pass": C["green"], "needs confirmation": C["orange"], "ignored": C["grey"]}
TYPE_COLORS = {"Dish": "#E3ECF6", "Food": "#E1F1FB", "FoodGroup": "#EFEAF6", "Nutrient": "#FDF1E3",
               "GlucoseState": "#FBE9E7", "Symptom": "#FBE9E7", "Action": "#E6F2E7", "Barrier": "#EEF0F3",
               "Person": "#EEF0F3", "Condition": "#EEF0F3"}
TYPE_EDGE = {"Dish": C["navy"], "Food": C["blue"], "FoodGroup": C["purple"], "Nutrient": C["orange"],
             "GlucoseState": C["red"], "Symptom": C["red"], "Action": C["green"], "Barrier": C["slate"],
             "Person": C["slate"], "Condition": C["slate"]}


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=C["line"], linewidth=0.6)


def plot_glucose(perc, ax=None, title: str | None = None):
    """Replayed glucose window with sensors, target band, meal and detected episodes."""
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
    _style(ax)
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


def draw_knowledge_graph(g: nx.DiGraph, highlight_nodes=(), highlight_edges=(), ax=None, title=None):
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
                                     bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85))
    for n, (x, y) in pos.items():
        t = g.nodes[n]["type"]
        ax.text(x, y, textwrap.fill(n.replace("_", " ").replace(":", ": "), 14), ha="center", va="center", fontsize=7.5,
                fontweight="bold" if n in hn else "normal",
                bbox=dict(boxstyle="round,pad=0.35", fc=TYPE_COLORS[t],
                          ec=C["red"] if n in hn else TYPE_EDGE[t], lw=2.2 if n in hn else 0.9))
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


def highlight_for(result, kb) -> tuple[set, set, list]:
    """Nodes/edges of the knowledge graph that explain one result, plus the foods to draw around."""
    f, out = result.knowledge["facts"], result.output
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
    action = out.get("action")
    if action in kb.g and state and kb.g.has_edge(action, state):
        nodes.add(action); edges.add((action, state))
    for b in f.get("barriers", []):
        nodes |= {b, "post_meal_walk", f["user"]}; edges |= {("post_meal_walk", b), (f["user"], b)}
    ev = f.get("evidence") or {}
    if ev.get("alternative"):
        nodes.add(ev["alternative"])
        edges |= {(c, ev["alternative"]) for c in f.get("contributors", {}) if ev["alternative"] in kb.alternatives(c)}
    foods = sorted(set(f.get("foods", [])) | ({ev["alternative"]} if ev.get("alternative") else set())) or ["burrito", "salad"]
    return nodes, edges, foods


def export_clinician_pdf(result, path) -> None:
    """One-page summary for the (demo) clinician account."""
    cs = result.output["clinician_summary"]
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.07, 0.95, "Ward — professional review summary", fontsize=16, fontweight="bold", color=C["navy"])
    fig.text(0.07, 0.928, f"Generated by the Ward research prototype for scenario {result.scenario['id']} · "
             "not a medical device", fontsize=9, color=C["slate"])
    y = 0.89
    for k, v in cs.items():
        fig.text(0.07, y, k.capitalize(), fontsize=10, fontweight="bold", color=C["navy"])
        lines = textwrap.wrap(str(v), 78)
        for i, line in enumerate(lines):
            fig.text(0.32, y - i * 0.018, line, fontsize=10)
        y -= 0.018 * max(len(lines), 1) + 0.014
    ax = fig.add_axes([0.09, max(0.08, y - 0.36), 0.86, 0.3])
    plot_glucose(result.perception, ax=ax, title="Glucose around the event (replayed CGMacros data)")
    fig.savefig(path, format="pdf")
    plt.close(fig)
