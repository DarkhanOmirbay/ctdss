"""Ward 2.0 — Streamlit UI.   Run:  streamlit run app.py

Left: input and parameters. Top: the seven-step cognitive cycle for the current scenario.
Tabs: one per cognitive function (each shows its input → output contract and why the method was chosen),
the DSS element inside "5 Decision-making", and a Results page with the quality evaluation.
"""
from __future__ import annotations

import importlib.util
import io
import sys
import warnings
from contextlib import contextmanager
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Ward 2.0 · cognitive coach + DSS", page_icon="🩺", layout="wide")
if sys.version_info < (3, 11) or sys.version_info[:3] == (3, 14, 1):
    # 3.14.1 has a CPython bug (dataclasses with slots and init=False) that makes `import networkx` fail
    st.error(f"Ward needs Python 3.11 or newer, except 3.14.1 — this is Python {sys.version.split()[0]}. "
             "Python 3.14.1 has a known bug that breaks the networkx library; use 3.11–3.13, 3.14.0 or 3.14.2+ "
             "(README → Run it).")
    st.stop()

import altair as alt  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from ward import (Params, RawInput, STAGES, WardSystem, config, dss, load_scenarios,  # noqa: E402
                  raw_from_scenario)
from ward import viz  # noqa: E402
from ward.data import GlucoseReplay, TemplateError, load_template_csv, upload_persona  # noqa: E402
from ward.learning import FEATURE_LABELS, FEATURES, load_state  # noqa: E402
from ward.perception import meal_record  # noqa: E402
from ward.reasoning import rules_table  # noqa: E402

warnings.filterwarnings("ignore")

TEAM = "Darkhan Omirbay · Yerzen Arman · Beknur Yerzhanov"
TOPIC = "Ward 2.0 — a cognitive lifestyle coach for type 2 diabetes with a decision-support module"


def _dark_theme() -> bool:
    """The app runs in dark mode (.streamlit/config.toml); follow the theme if a viewer switches it."""
    try:
        return (st.context.theme.type or "dark") == "dark"
    except Exception:
        return True


DARK = _dark_theme()
if DARK:   # brighter tones that stay readable on the dark background
    ALT_COLORS = {"post_meal_walk": "#66BB6A", "swap_alternative": "#42A5F5", "food_order": "#9575CD",
                  "reduce_starch_portion": "#FFA726", "water_instead_of_sugary_drink": "#26C6DA",
                  "keep_routine": "#90A4AE"}
    GATE_COLORS = {"pass": "#66BB6A", "needs confirmation": "#FFA726", "ignored": "#78909C"}
    CRIT_COLORS = {"benefit_mgdl": "#42A5F5", "acceptance": "#66BB6A", "evidence": "#26C6DA",
                   "extra_time_min": "#FFD54F", "effort": "#FFA726", "risk": "#EF5350"}
    INK, MUTED, ACCENT, VERSUS = "#E6EDF3", "#9AA5B1", "#8CC4F0", ["#42A5F5", "#78909C"]
else:
    ALT_COLORS = {"post_meal_walk": "#2E7D32", "swap_alternative": "#1B7DB5", "food_order": "#6A4C93",
                  "reduce_starch_portion": "#B45309", "water_instead_of_sugary_drink": "#0E7490",
                  "keep_routine": "#7A8794"}
    GATE_COLORS = {"pass": "#2E7D32", "needs confirmation": "#B45309", "ignored": "#9AA5B1"}
    CRIT_COLORS = {"benefit_mgdl": "#1B7DB5", "acceptance": "#2E7D32", "evidence": "#0E7490",
                   "extra_time_min": "#D9A441", "effort": "#B45309", "risk": "#B42318"}
    INK, MUTED, ACCENT, VERSUS = "#1F3A5F", "#5F6B7A", "#1F3A5F", ["#1F3A5F", "#9AA5B1"]
STAGE_ICONS = ["👁️", "🎯", "🗄️", "🧠", "⚖️", "📤", "📈"]
ML_AVAILABLE = bool(importlib.util.find_spec("transformers") and importlib.util.find_spec("torch"))

# translucent fills work on either background; only the accent colour depends on the theme
st.markdown(f"""<style>
.block-container {{padding-top: 1.6rem; max-width: 1500px;}}
div[data-testid="stMetric"] {{background: rgba(128,128,128,0.10); border-radius: 10px; padding: 0.5rem 0.8rem;}}
.step-card {{border: 1px solid rgba(128,128,128,0.35); border-radius: 10px; padding: 0.55rem 0.6rem;
            min-height: 132px; background: rgba(128,128,128,0.08); font-size: 0.82rem; line-height: 1.25;}}
.step-card b {{font-size: 0.9rem; color: {ACCENT};}}
.step-card .ms {{opacity: 0.6;}}
.chain {{font-size: 0.95rem; padding: 0.45rem 0.7rem; background: rgba(27,125,181,0.16); border-radius: 8px;}}
.contract {{font-size: 0.85rem; opacity: 0.72;}}
</style>""", unsafe_allow_html=True)


@contextmanager
def figure(figsize):
    """A matplotlib figure that matches the app theme: transparent background, light text in dark mode."""
    with plt.style.context("dark_background" if DARK else "default"):
        fig, ax = plt.subplots(figsize=figsize)
        fig.patch.set_alpha(0.0)
        ax.set_facecolor("none")
        yield fig, ax
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", transparent=True)
    plt.close(fig)
    st.image(buf.getvalue(), width="stretch")


# ----------------------------------------------------------------------------- session
def ss(key, default=None):
    if key not in st.session_state:
        st.session_state[key] = default
    return st.session_state[key]


@st.cache_resource(show_spinner=False)
def demo_system() -> WardSystem:
    return WardSystem(db_path=config.MEMORY_DB)


def system() -> WardSystem:
    return st.session_state.get("upload_system") or demo_system()


def label(a: str) -> str:
    return dss.load_actions().loc[a, "label"] if a in dss.load_actions().index else a.replace("_", " ")


def short(a: str) -> str:
    """Short name of an alternative for chart axes and legends."""
    return dss.load_actions().loc[a, "short"] if a in dss.load_actions().index else a.replace("_", " ")


# compact column headers for the ranking table; the arrow is the criterion type (↑ benefit, ↓ cost)
SHORT = {"benefit_mgdl": "↑ reduction mg/dL", "acceptance": "↑ acceptance", "evidence": "↑ evidence",
         "extra_time_min": "↓ time min", "effort": "↓ effort", "risk": "↓ risk"}


def walk_status(problem) -> str:
    al = problem.alternatives
    if "post_meal_walk" not in al.index:
        return "not an option here"
    return "allowed" if al.loc["post_meal_walk", "feasible"] else f"blocked ({al.loc['post_meal_walk', 'blocked_reason']})"


def memory_view(dec) -> list[str]:
    """What the decision looked like — used for the 'with vs without memory' comparison."""
    pr, model = dec.problem, getattr(dec.state, "model", None)
    swap = (pr.alternatives.loc["swap_alternative", "detail"].split(" (")[0]
            if "swap_alternative" in pr.alternatives.index else "—")
    return [label(dec.proposal) if dec.proposal else "—",
            f"v{model.version} ({model.n} meals)" if model else "none — generic estimate",
            walk_status(pr), f"{pr.matrix['evidence'].sum():.2f}", swap]


def contract(text: str, why: str) -> None:
    st.markdown(f"<div class='contract'>⇢ {text}</div>", unsafe_allow_html=True)
    with st.expander("Method & why", expanded=False):
        st.markdown(why)


def reset_memory(load_demo: bool) -> None:
    """Button callback (runs before widgets are drawn, so it may change their values)."""
    system().reset()
    for k in ("cycle", "human", "feedback_result", "choice_learning", "prev_cycle", "blind"):
        st.session_state.pop(k, None)
    if load_demo:
        st.session_state.pop("upload_system", None)
        st.session_state["source"] = "Prepared scenario"
        st.session_state["scenario_id"] = "E1"
    st.session_state["toast"] = ("Demo loaded: E1 is selected — press ▶ Run." if load_demo
                                 else "Memory cleared — Ward starts from scratch.")


def save_upload(file, folder: str) -> str:
    path = config.OUTPUT_DIR / "uploads" / folder
    path.mkdir(parents=True, exist_ok=True)
    target = path / Path(file.name).name
    target.write_bytes(file.getbuffer())
    return str(target)


# ----------------------------------------------------------------------------- sidebar: input
scenarios = load_scenarios()
with st.sidebar:
    st.markdown("### 1 · Input")
    source = st.radio("Input source", ["Prepared scenario", "Any logged meal", "Own data"], key="source",
                      help="Scenarios replay prepared moments; logged meals replay any of the 30 recorded meals; "
                           "own data lets you type a meal, upload a photo/voice note or a whole CGM file.")
    raw = None
    feedback_hint = None
    if source == "Prepared scenario":
        if "upload_system" in st.session_state:
            del st.session_state["upload_system"]
        sid = st.selectbox("Scenario", [s["id"] for s in scenarios], key="scenario_id",
                           format_func=lambda i: f"{i} — {next(s['title'] for s in scenarios if s['id'] == i)}")
        sc = next(s for s in scenarios if s["id"] == sid)
        text = st.text_area("Meal note (editable)", sc.get("text") or "", key=f"text_{sid}", height=80)
        sleep = st.slider("Sleep last night (h)", 3.0, 10.0, float(sc.get("sleep_hours") or 7.0), 0.5, key=f"sleep_{sid}")
        st.caption(f"Analysis time {sc['analysis_time']}" + (f" · meal {sc['meal_time']}" if sc.get("meal_time") else "")
                   + (" · photo ✓" if sc.get("photo") else "") + (" · voice ✓" if sc.get("voice") else ""))
        sc2 = dict(sc, text=text or None, sleep_hours=sleep)
        raw = raw_from_scenario(sc2)
        feedback_hint = sc.get("feedback")
    elif source == "Any logged meal":
        if "upload_system" in st.session_state:
            del st.session_state["upload_system"]
        meals = demo_system().replay.meals()
        options = [t for t, row in meals.iterrows() if meal_record(row)["plausible"]]
        t = st.selectbox("Logged meal (CGMacros participant 36)", options, key="logged_meal",
                         format_func=lambda x: f"{x:%a %d %b %H:%M} · {meals.loc[x, 'meal_type']} · "
                                               f"{meals.loc[x, 'carbs']:.0f} g carbs")
        text = st.text_area("What did you eat? (optional)", "", key="logged_text", height=70,
                            placeholder="e.g. Chicken burrito with white rice and beans")
        raw = RawInput(analysis_time=t + pd.Timedelta(minutes=config.POSTMEAL_MIN), meal_time=t, text=text or None,
                       scenario_id=f"meal {t:%m-%d %H:%M}", title=f"logged {meals.loc[t, 'meal_type']}",
                       source="logged meal")
    else:
        st.caption("Type or upload your own data. Without a CGM file the meal is matched to the recording.")
        up_csv = st.file_uploader("Your CGM file (CSV, template in data/templates)", type=["csv"], key="up_csv")
        if up_csv is not None:
            try:
                df = load_template_csv(up_csv)
                key = f"{up_csv.name}-{len(df)}"
                if st.session_state.get("upload_key") != key:
                    st.session_state["upload_system"] = WardSystem(
                        db_path=config.OUTPUT_DIR / "uploads" / "upload_memory.db", replay=GlucoseReplay(df),
                        persona=upload_persona())
                    st.session_state["upload_system"].reset()
                    st.session_state["upload_key"] = key
                st.success(f"{len(df)} rows, {int(df['meal_type'].notna().sum())} meals read")
            except TemplateError as exc:
                st.error("File does not follow the template: " + "; ".join(exc.problems))
                st.session_state.pop("upload_system", None)
        else:
            st.session_state.pop("upload_system", None)
        replay = system().replay
        meals = replay.meals()
        options = [t for t, row in meals.iterrows() if meal_record(row)["plausible"]]
        t = st.selectbox("Meal to analyse", options, key="own_meal",
                         format_func=lambda x: f"{x:%d %b %H:%M} · {meals.loc[x, 'meal_type']}")
        text = st.text_area("Meal note", "", key="own_text", height=70, placeholder="What did you eat?")
        photo = st.file_uploader("Meal photo (optional)", type=["jpg", "jpeg", "png"], key="own_photo")
        voice = st.file_uploader("Voice note (optional, .wav)", type=["wav"], key="own_voice")
        raw = RawInput(analysis_time=t + pd.Timedelta(minutes=config.POSTMEAL_MIN), meal_time=t, text=text or None,
                       photo=save_upload(photo, "photos") if photo else None,
                       voice=save_upload(voice, "voice") if voice else None,
                       scenario_id=f"own {t:%m-%d %H:%M}", title="own input", source="upload")

    st.markdown("### Parameters")
    spike = st.slider("Spike threshold (mg/dL rise)", 30, 80, int(config.SPIKE_DELTA), 5, key="p_spike",
                      help="Assumption: a rise this large counts as a post-meal spike (Reasoning R5).")
    stable = st.slider("Stable threshold (mg/dL rise)", 10, 45, int(config.STABLE_DELTA), 5, key="p_stable")
    thr = st.slider("Attention threshold", 0.2, 0.8, float(config.SELECT_THRESHOLD), 0.05, key="p_thr",
                    help="Items scoring below this are ignored by Attention and never reach Reasoning.")
    use_models = st.toggle("Photo & voice models (ViT, Whisper)", value=ML_AVAILABLE, disabled=not ML_AVAILABLE,
                           key="p_models", help="Optional extras (requirements-ml.txt). Without them Ward uses "
                                                "the meal text and the voice-note transcript.")
    params = Params(spike_delta=spike, stable_delta=stable, select_threshold=thr)

    st.markdown("### Run")
    run_clicked = st.button("▶ Run cognitive cycle", type="primary", width="stretch")
    c1, c2 = st.columns(2)
    c1.button("Load demo", width="stretch", help="Forget everything and start the E1 → E3 demo",
              on_click=reset_memory, args=(True,))
    c2.button("Forget memory", width="stretch", help="Delete long-term memory and learned parameters",
              on_click=reset_memory, args=(False,))
    st.caption("Research prototype · not a medical device · data: CGMacros (CC BY-NC-SA 4.0)")

if st.session_state.get("toast"):
    st.toast(st.session_state.pop("toast"))

if run_clicked and raw is not None:
    s = system()
    s.use_models = bool(use_models)
    with st.spinner("Running Perception → Attention → Memory → Reasoning → Decision-making → Action → Learning …"):
        try:
            if "cycle" in st.session_state:
                st.session_state["prev_cycle"] = st.session_state["cycle"]
            st.session_state["cycle"] = s.run(raw, params=params)
            st.session_state["feedback_hint"] = feedback_hint
            for k in ("human", "feedback_result", "choice_learning", "blind"):
                st.session_state.pop(k, None)
        except KeyError as exc:
            st.error(f"Could not analyse this input: {exc}")
        except Exception as exc:  # never show a traceback in the demo
            st.error(f"The cycle stopped: {type(exc).__name__}: {exc}")

# ----------------------------------------------------------------------------- header
st.markdown("## 🩺 Ward 2.0 · cognitive coach with decision support")
st.caption(f"{TOPIC} · Team: {TEAM} · Ward recommends — **you decide**.")
cycle = st.session_state.get("cycle")
if cycle is None:
    st.info("Choose an input on the left and press **▶ Run cognitive cycle**. For the demo: **Load demo** → Run (E1) → "
            "look at the ranking in *5 · Decision-making* → give feedback in *7 · Learning* → select E3 → Run.")
    cols = st.columns(7)
    for col, name, icon in zip(cols, STAGES, STAGE_ICONS):
        col.markdown(f"<div class='step-card'><b>{icon} {name}</b><br><br>waiting for input</div>", unsafe_allow_html=True)
    st.stop()

s = system()
p, a, m, r, d = cycle.perception, cycle.attention, cycle.memory, cycle.reasoning, cycle.decision
run_params = cycle.flags.get("params") or params
st.markdown(f"**{cycle.raw.scenario_id} · {cycle.raw.title}** — analysis at {p.t:%a %d %b %Y %H:%M}"
            + (f" · caught up on {cycle.flags['caught_up']} earlier meal(s) first" if cycle.flags.get("caught_up") else ""))
cols = st.columns(7)
for i, (col, (name, line)) in enumerate(zip(cols, cycle.summary().items())):
    col.markdown(f"<div class='step-card'><b>{STAGE_ICONS[i]} {i + 1} · {name}</b><br>"
                 f"<span class='ms'>{cycle.timings.get(name, 0):.0f} ms</span><br>{line}</div>",
                 unsafe_allow_html=True)

tabs = st.tabs([f"{i + 1} · {n}" for i, n in enumerate(STAGES)] + ["Results"])


# ----------------------------------------------------------------------------- 1 Perception
with tabs[0]:
    st.markdown("**What Ward sees:** the real CGM signal up to the analysis time, cleaned and turned into features, "
                "plus what you typed, photographed or said.")
    contract("Input: RawInput (CGM + activity replayed to the analysis time, meal log, text, photo, voice) → "
             "Output: PerceptionResult (clean 5-min signal, quality score, glucose & meal-response features, foods, "
             "symptoms, events) → used by Attention",
             "- **Cleaning:** two CGM sensors resampled to 5 min, implausible values removed, gaps ≤ 15 min interpolated, "
             "backup sensor calibrated to the primary with a rolling 24-h median offset, 20/20 agreement check.\n"
             "- **Features:** pre-meal baseline, peak, rise, minutes > 180 mg/dL, time to peak, iAUC; post-meal METs.\n"
             "- **Text:** rule-based NLP (tokens, plurals, multi-word lexicon, negation) — transparent and offline.\n"
             "- **Photo / voice (optional):** ViT Food-101 classifier and Whisper tiny; without them the transcript is used.\n"
             "- **Why:** real sensor data is noisy; every step keeps quality flags instead of silently fixing data.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"Glucose now (trend {p.glucose.get('trend')})", f"{p.glucose.get('current')} mg/dL")
    c2.metric("Data quality (0–1)", f"{p.quality['score']:.2f}", help="; ".join(p.quality["flags"]))
    if p.meal and p.meal["response"].get("complete"):
        resp = p.meal["response"]
        c3.metric(f"{p.meal['meal_type'].title()} rise (peak {resp['peak']:.0f})", f"{resp['delta']:+.0f} mg/dL")
        c4.metric(f"Activity after meal ({p.meal['post_meal_activity']['mean_mets']} METs)",
                  p.meal["post_meal_activity"]["level"])
    with figure((11, 3.3)) as (fig, ax):
        viz.plot_glucose(p, ax=ax, dark=DARK)
    left, right = st.columns(2)
    with left:
        st.markdown("**Extracted features**")
        rows = []
        if p.meal:
            mr = p.meal
            rows += [("meal", f"{mr['meal_type']} · {mr['carbs']:.0f} g carbs, {mr['protein']:.0f} g protein, "
                              f"{mr['fiber']:.0f} g fibre" + ("" if mr["plausible"] else " · IMPLAUSIBLE LOG")),
                     ("foods (fused)", ", ".join(f"{k} ({'; '.join(v)})" for k, v in mr["foods"]["foods"].items()) or "—"),
                     ("excluded by negation", ", ".join(mr["foods"]["excluded"]) or "—")]
            for k in ("baseline", "peak", "delta", "minutes_above_180", "time_to_peak_min", "iauc"):
                rows.append((k.replace("_", " "), mr["response"].get(k)))
        rows += [("time in range (window)", f"{p.glucose.get('tir_pct')} %"), ("events", ", ".join(e["type"] for e in p.events) or "—")]
        st.dataframe(pd.DataFrame(rows, columns=["feature", "value"]).astype(str), hide_index=True, width="stretch")
    with right:
        st.markdown("**Text, photo, voice**")
        if p.text:
            st.write(f"Text → foods {p.text['foods'] or '—'}, negated {p.text['negated_foods'] or '—'}, "
                     f"symptoms {p.text['symptoms'] or '—'}")
        if p.photo_path:
            st.image(p.raw.resolve(p.photo_path), width=220)
            if p.photo and p.photo.get("available"):
                st.write(f"Photo model → **{p.photo['label']}** ({p.photo['confidence']:.2f}); top-3 {p.photo['top_k']}")
            else:
                st.caption("Photo model not installed/enabled — the meal text is used (see requirements-ml.txt).")
        if p.voice:
            st.write(f"Voice → “{p.voice['text']}”  \n*{p.voice['method']}*")
        if not (p.text or p.photo_path or p.voice):
            st.caption("No text, photo or voice for this input.")
        st.markdown("**Quality flags:** " + ("; ".join(p.quality["flags"]) or "none"))


# ----------------------------------------------------------------------------- 2 Attention
with tabs[1]:
    st.markdown("**What matters now:** every perceived item gets an importance score; only items above the threshold "
                "go on to Memory and Reasoning.")
    contract("Input: PerceptionResult → Output: AttentionResult (ranked items, focus, selected, ignored with reasons) "
             "→ Memory retrieves for the focus; Reasoning builds facts only from selected items",
             "- **Meal importance** = 0.30·rise + 0.20·peak + 0.15·time > 180 + 0.10·speed + 0.15·deviation from your usual "
             "response + 0.10·no activity afterwards (each part 0–1).\n"
             "- **Novelty:** IsolationForest over your meal responses flags unusual ones.\n"
             "- **Safety first:** confirmed lows and symptoms have fixed top priority; sensor-noise items are filtered.\n"
             "- **Gate:** low-confidence items go to 'needs confirmation' instead of autonomous coaching.\n"
             "- **Why:** transparent weights you can read, plus a data-driven novelty signal.")
    if a.ranking.empty:
        st.info("No candidate items — nothing needed attention in this window.")
    else:
        rk = a.ranking.copy()
        chart = alt.Chart(rk).mark_bar().encode(
            x=alt.X("score:Q", scale=alt.Scale(domain=[0, 1], nice=False), title="importance score (dashed = threshold)"),
            y=alt.Y("item:N", sort="-x", title=None, axis=alt.Axis(labelLimit=320)),
            color=alt.Color("gate:N", scale=alt.Scale(domain=list(GATE_COLORS), range=list(GATE_COLORS.values())),
                            legend=alt.Legend(orient="right", title="gate")),
            tooltip=["item", "category", "score", "confidence", "gate"])
        rule = alt.Chart(pd.DataFrame({"t": [a.threshold]})).mark_rule(strokeDash=[4, 4], color=INK).encode(x="t:Q")
        st.altair_chart((chart + rule).properties(height=90 + 40 * len(rk)), width="stretch")
        st.table(rk[["rank", "item", "category", "gate"]].assign(
            score=rk["score"].map("{:.2f}".format), confidence=rk["confidence"].map("{:.2f}".format),
            why=rk["reasons"].apply(lambda x: "; ".join(x))).set_index("rank"))
        if a.meal_score:
            names = {"rise": "rise", "peak": "peak above 140", "time_high": "time above 180", "speed": "speed of rise",
                     "personal": "vs your usual", "sedentary": "no activity after"}
            st.markdown(f"**Why the meal scores {a.meal_score['score']:.2f}** — weighted parts (weights in *Method & why*)")
            parts = pd.DataFrame([{"part": names.get(k, k), "contribution": v} for k, v in a.meal_score["parts"].items()])
            st.altair_chart(alt.Chart(parts).mark_bar(color=CRIT_COLORS["benefit_mgdl"]).encode(
                x=alt.X("contribution:Q", title="contribution to the meal score"),
                y=alt.Y("part:N", sort="-x", title=None, axis=alt.Axis(labelLimit=320))), width="stretch")


# ----------------------------------------------------------------------------- 3 Memory
with tabs[2]:
    st.markdown("**What Ward remembers:** working memory for this session and long-term memory on disk. What is "
                "retrieved here changes the advice later.")
    contract("Input: AttentionResult → Output: MemoryResult (retrieved meals, stable meals, barriers, feedback history, "
             "meal log; what was written) → Reasoning (constraints, evidence) and Learning (training data)",
             "- **Working memory:** last 3 h of readings, selected items, current recommendation (cleared on restart).\n"
             "- **Long-term memory:** SQLite tables — meals, recommendations, decisions, feedback, preferences, learned "
             "parameters, learning log. Survives restarts; *Forget memory* deletes it.\n"
             "- **Privacy:** e-mails/phones are redacted from notes; photo paths are kept only with consent.\n"
             "- **Why:** a coach must remember what worked and what you cannot do.")
    c = m.counts
    cc = st.columns(5)
    for col, k in zip(cc, ("meal_events", "recommendations", "decisions", "feedback", "learned_params")):
        col.metric(k.replace("_", " "), c.get(k, 0))
    left, right = st.columns(2)
    with left:
        st.markdown("**Retrieved for this cycle**")
        bars = m.retrieved.get("barriers") or {}
        st.markdown("Barriers: " + ("; ".join(f"**{k.split(':', 1)[-1]}** ({v})" for k, v in bars.items()) or "none"))
        fbk = m.retrieved.get("action_feedback") or {}
        st.markdown("Feedback history: " + ("; ".join(
            f"{label(a) if a else 'no action'}: " + ", ".join(f"{resp} {n}×" for resp, n in h.items())
            for a, h in fbk.items()) or "none"))
        sm = pd.DataFrame(m.retrieved.get("stable_meals", []))
        st.markdown(f"Stable meals of this type (rise < {run_params.stable_delta:.0f} mg/dL): **{len(sm)}**")
        if len(sm):
            view = sm.assign(meal_time=pd.to_datetime(sm["meal_time"]).dt.strftime("%a %d %b %H:%M"),
                             foods=sm["foods"].apply(lambda fs: ", ".join(fs) if fs else "—"))
            st.dataframe(view[["meal_time", "carbs", "rise", "mean_mets", "foods"]], hide_index=True, width="stretch",
                         column_config={"meal_time": "meal", "carbs": st.column_config.NumberColumn("carbs g", format="%.0f"),
                                        "rise": st.column_config.NumberColumn("rise mg/dL", format="%+.0f"),
                                        "mean_mets": st.column_config.NumberColumn("METs after", format="%.1f")})
        st.markdown("**Written:** " + ("; ".join(m.written) or "nothing new"))
    with right:
        st.markdown("**Same input, with vs without long-term memory**")
        if d.problem is not None:
            if st.session_state.get("blind") is None or st.session_state["blind"][0] is not cycle:
                st.session_state["blind"] = (cycle, s.counterfactual(cycle.raw, params=run_params, memory_enabled=False))
            blind = st.session_state["blind"][1]
            if blind.decision.problem is not None:
                cmp = pd.DataFrame({"with memory": memory_view(d), "without memory": memory_view(blind.decision)},
                                   index=["system proposal", "personal rise model", "walk after this meal",
                                          "personal evidence (sum)", "swap plan"])
                st.table(cmp)
                st.caption("Without memory Ward has no barriers, no personal evidence and nothing learned.")
        with st.expander("Working memory snapshot"):
            st.json(m.working, expanded=False)
        log = m.retrieved.get("meal_log")
        if log is not None and len(log):
            with st.expander(f"Meal log recalled ({len(log)} meals)"):
                st.dataframe(log[["meal_time", "meal_type", "carbs", "fiber", "mean_mets", "rise", "source"]],
                             hide_index=True, width="stretch")


# ----------------------------------------------------------------------------- 4 Reasoning
with tabs[3]:
    st.markdown("**How Ward reasons:** IF–THEN rules run over the facts until nothing new follows; each step is shown.")
    contract("Input: MemoryResult (+ selected items) → Output: ReasoningResult (state, fired rules in order, graph "
             "paths, alternatives, constraints, evidence, risk) → Decision-making",
             "- **Forward chaining** over 12 rules; safety rules (R1–R4) come first and block coaching.\n"
             "- **Knowledge graph** (networkx): dishes → components → food groups → nutrients → glucose states → actions, "
             "barriers that block actions, healthier alternatives.\n"
             "- **Outputs for the DSS:** alternatives (R8), constraints from stored barriers (R9), personal evidence from "
             "memory (R10), safety risk (R11).\n"
             "- **Why:** explainable, testable inference; every conclusion has a visible reason.")
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        st.markdown(f"**Inference trace** · state `{r.state or 'none'}`")
        for f in r.fired:
            st.markdown(f"**{f['step']}. {f['rule']} {f['name']}** — {f['because']}")
        with st.expander("All rules"):
            st.dataframe(rules_table(), hide_index=True, width="stretch")
    with right:
        st.markdown("**Handed to Decision-making**")
        if r.candidates:
            st.dataframe(pd.DataFrame([{
                "alternative (R8)": label(k),
                "constraint (R9)": r.blocked.get(k, "—"),
                "evidence (R10)": round(float(r.evidence.get(k, {}).get("score", 0.0)), 2),
                "risk (R11)": round(float(r.risk.get(k, 0.0)), 2)} for k in r.candidates]),
                hide_index=True, width="stretch")
            st.caption("Evidence = earlier stable meals that support the change; risk = walking while glucose is low "
                       "and falling.")
        else:
            st.info("No lifestyle alternatives: " + ("safety state — " + ", ".join(r.required) if r.required
                                                    else "nothing to decide for this input."))
    nodes, edges, foods = viz.highlight_for(r, s.kb, d.proposal)
    with figure((16, 7.5)) as (fig, ax):
        viz.draw_knowledge_graph(viz.knowledge_subgraph(s.kb, foods), nodes, edges, ax=ax, dark=DARK,
                                 title="Knowledge graph — red = the path behind this decision")


# ----------------------------------------------------------------------------- 5 Decision-making + DSS
with tabs[4]:
    st.markdown("**What to do:** Ward first applies the safety gate, then ranks the alternatives on six criteria. "
                "Below, the DSS lets **you** change the priorities and make the final decision.")
    contract("Input: ReasoningResult + learned state → Output: DecisionResult (status, system proposal, DSS problem and "
             "ranking) → Action",
             "- **Safety gate:** hypoglycaemia → safety alert; unverified low → fingerstick; low confidence → ask first.\n"
             "- **System's own choice (T5):** WSM over the DSS matrix with the policy weights Ward learned from your "
             "earlier choices.\n- **Why WSM:** transparent and compensatory; contributions explain the result. TOPSIS "
             "is computed as a cross-check, AHP can set the weights, Monte Carlo tests robustness.")
    box = st.container(border=True)
    if d.status != "routine_eligible":
        box.error(f"**System decision: {d.decision.replace('_', ' ')}** — " + " · ".join(x.replace("_", " ") for x in d.reasons))
        box.markdown(f"_{cycle.action.message}_")
        if d.status in ("safety_alert", "confirmation_required"):
            st.info("The lifestyle DSS is paused: safety comes first. Run a routine scenario (E1–E3 or a logged meal) to use it.")
    else:
        box.success(f"**System decision (Ward's own choice): {d.decision.replace('_', ' ')}** → proposes "
                    f"**{label(d.proposal)}** · WSM {d.system.table.loc[d.proposal, 'wsm']:.2f} with Ward's policy "
                    f"weights  \n{d.reasons[0]}" + ("" if d.system.agreement else " · TOPSIS disagrees — a close call"))

    @st.fragment
    def dss_panel():
        problem = d.problem
        st.markdown("<div class='chain'><b>DSS chain</b> · data (Perception, Memory) → models (personal rise model, "
                    "rules, Beta acceptance) → alternatives (Reasoning R8) → criteria (6, below) → recommendation "
                    "(WSM) → <b>decision: you</b></div>", unsafe_allow_html=True)
        ck = f"{cycle.raw.scenario_id}-{p.t}"
        policy = d.policy_weights
        if st.session_state.get("w_cycle") != ck:
            for k in dss.KEYS:
                st.session_state[f"w_{k}"] = int(round(policy[k] * 100))
            st.session_state["w_cycle"] = ck
        left, right = st.columns([1, 1.6], gap="large")
        with left:
            st.markdown("**Your priorities (weights)**")
            presets = {"Policy": (policy, "Ward's policy weights (learned from your earlier choices)"),
                       "Effect": ({**{k: 5 for k in dss.KEYS}, "benefit_mgdl": 60}, "Glucose effect first"),
                       "Easy": ({**{k: 5 for k in dss.KEYS}, "effort": 45, "extra_time_min": 30},
                                "Easy to do: low effort and little extra time"),
                       "Equal": ({k: 1 for k in dss.KEYS}, "All six criteria equally important")}
            pcols = st.columns(len(presets))
            for col, (name, (w, tip)) in zip(pcols, presets.items()):
                if col.button(name, key=f"preset_{name}", width="stretch", help=tip):
                    tot = sum(w.values())
                    for k in dss.KEYS:
                        st.session_state[f"w_{k}"] = int(round(100 * w[k] / tot))
                    st.rerun(scope="fragment")
            raw_w = {}
            for crit in dss.CRITERIA:
                k = crit["key"]
                arrow = "↑ benefit" if crit["direction"] == "benefit" else "↓ cost"
                raw_w[k] = st.slider(f"{crit['label']} ({crit['unit']}, {arrow})", 0, 100, key=f"w_{k}",
                                     help=crit["source"])
            if sum(raw_w.values()) == 0:
                st.error("All weights are zero — set at least one priority.")
                return
            weights = {k: v / sum(raw_w.values()) for k, v in raw_w.items()}
            st.caption("Normalised: " + ", ".join(f"{dss.LABELS[k].split()[0].lower()} {v:.0%}" for k, v in weights.items()))
            with st.expander("Set weights with AHP (pairwise comparisons)"):
                st.caption("Saaty scale: 1 equal … 9 extreme. Positive = the first criterion is more important.")
                keys = dss.KEYS
                judg = {}
                scale = [-9, -7, -5, -3, 1, 3, 5, 7, 9]
                for i in range(len(keys)):
                    for j in range(i + 1, len(keys)):
                        v = st.select_slider(f"{dss.LABELS[keys[i]]} vs {dss.LABELS[keys[j]]}", options=scale, value=1,
                                             key=f"ahp_{i}_{j}")
                        judg[(i, j)] = float(v) if v > 0 else 1 / abs(v)
                res = dss.mcda.ahp_weights(dss.mcda.ahp_matrix(judg, len(keys)))
                st.write("AHP weights: " + ", ".join(f"{dss.LABELS[k].split()[0]} {w:.0%}" for k, w in zip(keys, res.weights))
                         + f" · consistency ratio **{res.cr:.3f}** ({'OK ≤ 0.10' if res.consistent else 'revise > 0.10'})")
                def use_ahp(ws=tuple(res.weights)):
                    for k, w in zip(keys, ws):
                        st.session_state[f"w_{k}"] = int(round(w * 100))
                st.button("Use AHP weights", key="ahp_apply", disabled=not res.consistent, on_click=use_ahp)
            st.markdown("**What-if constraints**")
            allow = [k for k in problem.alternatives.index[~problem.alternatives["feasible"]]
                     if st.checkbox(f"Allow '{label(k)}' anyway ({problem.alternatives.loc[k, 'blocked_reason']})",
                                    key=f"allow_{k}_{ck}")]
            limit = st.slider("Maximum extra time (min)", 0, 30, 30, 5, key=f"limit_{ck}")
            with st.expander("Edit time and effort ratings"):
                cat = dss.load_actions().loc[problem.alternatives.index, ["label", "extra_time_min", "effort"]]
                edited = st.data_editor(cat, key=f"ratings_{ck}", disabled=["label"], width="stretch",
                                        column_config={"effort": st.column_config.NumberColumn(min_value=0, max_value=10, step=1),
                                                       "extra_time_min": st.column_config.NumberColumn(min_value=0, max_value=120, step=5)})
        # exactly the learned state Decision-making used for this cycle (not what Learning changed afterwards)
        prob = dss.build_problem(r, d.state, ratings=edited[["extra_time_min", "effort"]], allow_blocked=allow,
                                 max_time=None if limit >= 30 else limit)
        result = dss.evaluate(prob, weights)
        if result.recommended is None:
            with right:
                st.error("No feasible alternative under these constraints — relax a constraint on the left.")
            return
        t = result.table.sort_values("wsm", ascending=False)
        order = [short(k) for k in t.index]
        alt_scale = alt.Scale(domain=order, range=[ALT_COLORS.get(k, "#7A8794") for k in t.index])
        crit_scale = alt.Scale(domain=list(SHORT.values()), range=list(CRIT_COLORS.values()))
        with right:
            st.success(f"**Recommended for you: {label(result.recommended)}**  \n{result.explanation['sentence']}")
            st.markdown("**Ranking — what each criterion adds to the score**")
            contrib = result.contributions.loc[t.index].reset_index(names="action").melt(
                id_vars="action", var_name="criterion", value_name="contribution")
            contrib["alternative"] = contrib["action"].map(short)
            contrib["criterion"] = contrib["criterion"].map(SHORT)
            st.altair_chart(alt.Chart(contrib).mark_bar().encode(
                x=alt.X("sum(contribution):Q", title="WSM score = Σ weight × utility"),
                y=alt.Y("alternative:N", sort=order, title=None, axis=alt.Axis(labelLimit=220)),
                color=alt.Color("criterion:N", sort=list(SHORT.values()), scale=crit_scale,
                                legend=alt.Legend(orient="right", title=None, labelLimit=220)),
                tooltip=["alternative", "criterion", alt.Tooltip("contribution:Q", format=".3f")]).properties(
                height=40 * len(t)), width="stretch")
            deltas = result.explanation["deltas"]
            if len(deltas):
                st.markdown("**Why not the runners-up?**")
                gap = deltas.assign(criterion=deltas["criterion"].map({v: SHORT[k] for k, v in dss.LABELS.items()}),
                                    versus="vs " + deltas["versus_id"].map(short))
                bars = alt.Chart(gap).mark_bar().encode(
                    x=alt.X("contribution_gap:Q", title=f"score {short(result.recommended).lower()} gains (+) or loses (−)"),
                    y=alt.Y("criterion:N", sort=list(SHORT.values()), title=None, axis=alt.Axis(labelLimit=220)),
                    yOffset=alt.YOffset("versus:N", sort=["vs " + short(k) for k in result.runners_up]),
                    color=alt.Color("versus:N", title=None, sort=["vs " + short(k) for k in result.runners_up],
                                    scale=alt.Scale(range=VERSUS),
                                    legend=alt.Legend(orient="right", labelLimit=220)),
                    tooltip=["versus", "criterion", alt.Tooltip("recommended:Q", title="recommended value", format=".2f"),
                             alt.Tooltip("runner_up:Q", title="runner-up value", format=".2f"),
                             alt.Tooltip("contribution_gap:Q", title="score gap", format=".3f")])
                zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color=MUTED).encode(x="x:Q")
                st.altair_chart((bars + zero).properties(height=230), width="stretch")

        st.markdown("**Ranking table** — raw values of the six criteria, WSM score and the TOPSIS cross-check")
        show = t[["wsm_rank"] + dss.KEYS + ["wsm", "topsis", "topsis_rank"]].rename(
            columns={**SHORT, "wsm": "WSM", "topsis": "TOPSIS", "wsm_rank": "#", "topsis_rank": "TOPSIS #"})
        show.insert(1, "alternative", [short(k) for k in t.index])
        st.dataframe(show, hide_index=True, width="stretch", column_config={
            "#": st.column_config.NumberColumn(width=40),
            "alternative": st.column_config.TextColumn(width=130),
            "WSM": st.column_config.ProgressColumn(min_value=0, max_value=1, format="%.2f", width=110),
            "TOPSIS": st.column_config.NumberColumn(format="%.2f"),
            SHORT["benefit_mgdl"]: st.column_config.NumberColumn(format="%.1f", help=dss.CRITERIA[0]["source"]),
            SHORT["acceptance"]: st.column_config.NumberColumn(format="%.2f", help=dss.CRITERIA[1]["source"]),
            SHORT["evidence"]: st.column_config.NumberColumn(format="%.2f", help=dss.CRITERIA[2]["source"]),
            SHORT["extra_time_min"]: st.column_config.NumberColumn(format="%.0f", help=dss.CRITERIA[3]["source"]),
            SHORT["effort"]: st.column_config.NumberColumn(format="%.0f", help=dss.CRITERIA[4]["source"]),
            SHORT["risk"]: st.column_config.NumberColumn(format="%.1f", help=dss.CRITERIA[5]["source"])})
        st.caption("↑ benefit criterion (more is better) · ↓ cost criterion (less is better)"
                   + ("" if result.agreement else " · **TOPSIS ranks another option first — a close call.**")
                   + ("  \nNot ranked: " + "; ".join(f"{row.label} ({row.blocked_reason})"
                                                     for row in result.blocked.itertuples()) if len(result.blocked) else ""))

        g1, g2 = st.columns([1.45, 1], gap="large")
        with g1:
            st.markdown("**Sensitivity: change one weight, keep the others' proportions**")
            crit = st.selectbox("Criterion", dss.KEYS, format_func=lambda k: dss.LABELS[k], key=f"sens_{ck}")
            j = dss.KEYS.index(crit)
            ids = list(result.table.index)
            X = prob.matrix.loc[ids, dss.KEYS].to_numpy(float)
            wv = dss.weights_vector(weights)
            av, bv = dss.mcda.wsm_lines(X, wv, dss.BENEFIT, j)
            tt = np.linspace(0, 1, 51)
            lines = pd.DataFrame([{"weight": float(x), "alternative": short(ids[i]), "WSM": float(av[i] + bv[i] * x)}
                                  for i in range(len(ids)) for x in tt])
            base = alt.Chart(lines).mark_line(strokeWidth=2.5).encode(
                x=alt.X("weight:Q", title=f"weight of {dss.LABELS[crit].lower()}", axis=alt.Axis(format="%")),
                y=alt.Y("WSM:Q", title="WSM score"),
                color=alt.Color("alternative:N", scale=alt_scale, title=None,
                                legend=alt.Legend(orient="right", labelLimit=220)),
                tooltip=["alternative", alt.Tooltip("weight:Q", format=".0%"), alt.Tooltip("WSM:Q", format=".2f")])
            now = alt.Chart(pd.DataFrame({"w": [wv[j]]})).mark_rule(strokeDash=[4, 4], color=INK).encode(x="w:Q")
            st.altair_chart((base + now).properties(height=260), width="stretch")
            thr = result.thresholds.get(crit, [])
            st.caption("Dashed line = current weight " + f"{wv[j]:.0%}. Leader changes at: "
                       + (", ".join(f"**{x['t']:.0%}** ({short(x['from'])} → {short(x['to'])})" for x in thr)
                          if thr else "never — the leader is stable for this criterion"))
        with g2:
            st.markdown("**Robustness (Monte Carlo, 2 000 draws)**")
            pb = pd.DataFrame({"alternative": [short(k) for k in result.p_best], "P(best)": list(result.p_best.values())})
            st.altair_chart(alt.Chart(pb).mark_bar().encode(
                x=alt.X("P(best):Q", scale=alt.Scale(domain=[0, 1]), title="probability of ranking first",
                        axis=alt.Axis(format="%")),
                y=alt.Y("alternative:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220)),
                color=alt.Color("alternative:N", scale=alt_scale, legend=None),
                tooltip=["alternative", alt.Tooltip("P(best):Q", format=".0%")]).properties(height=40 * len(pb)),
                width="stretch")
            st.caption("Expected reduction (triangular) and acceptance (Beta) are drawn from their uncertainty; "
                       "the weights stay yours.")

        with st.expander("Method details & data sources"):
            st.markdown(
                "**WSM:** S_i = Σ_j w_j · u_ij with min–max utilities u (best = 1, worst = 0; constant criterion = 0.5). "
                "Min–max is used because several criteria are exactly 0 (time, risk, keep-routine benefit), where the "
                "lecture's ratio normalisation (min/x) is undefined.  \n**TOPSIS:** vector normalisation, weighted, "
                "distance to the ideal and anti-ideal, C = D⁻/(D⁺ + D⁻).  \n**Monte Carlo:** expected reduction drawn "
                "from a triangular distribution (model ± 50 %, food-order literature range), acceptance from its Beta "
                "posterior.  \n**Sensitivity:** WSM is linear in one weight when the others keep their proportions, "
                "so thresholds are exact line intersections (Lecture 7).")
            src = prob.alternatives[["label", "detail", "basis", "evidence_examples"]].rename(
                columns={"label": "alternative", "detail": "plan", "basis": "estimate basis", "evidence_examples": "evidence"})
            st.dataframe(src, hide_index=True, width="stretch")
            st.dataframe(pd.DataFrame(dss.CRITERIA)[["label", "unit", "direction", "source"]], hide_index=True,
                         width="stretch")

        with st.container(border=True):
            st.markdown("**Your decision** — Ward supports the choice; it does not make it for you.")
            options = list(t.index)
            choice = st.radio("Choose the action you will do", options, index=options.index(result.recommended),
                              format_func=label, horizontal=True, key=f"choice_{ck}")
            if st.button("✅ Confirm my decision", type="primary", key=f"confirm_{ck}"):
                action, learning = s.confirm(cycle, choice, weights, ranking=result)
                st.session_state["human"] = action
                st.session_state["choice_learning"] = learning
                st.toast(f"Decision recorded: {label(choice)} — see 6 · Action")
            human = st.session_state.get("human")
            if human is not None and human.decision is d:
                st.info(f"Recorded: **{label(human.chosen)}** (decided by you; Ward proposed {label(d.proposal)}). "
                        + (st.session_state["choice_learning"].changes[0] if st.session_state.get("choice_learning") else
                           "Same as Ward's proposal — policy unchanged."))

    if d.problem is not None:
        dss_panel()


# ----------------------------------------------------------------------------- 6 Action
with tabs[5]:
    st.markdown("**What leaves Ward:** a message for you, a PDF report, records in the database, a notification in "
                "the outbox, a calendar reminder — and an escalation to the care team when safety requires it.")
    contract("Input: DecisionResult (+ your choice) → Output: ActionResult (message, files, record ids) → Learning",
             "- **System action** in every cycle: deliver Ward's proposal.  \n- **Your decision** (DSS) is executed as a "
             "second action with its own record.  \n- **Why:** results must reach the person and the care team in "
             "standard formats: PDF, e-mail (.eml), JSON for other systems, iCalendar (.ics) reminders.")
    acts = [("Ward's delivery", cycle.action)]
    if st.session_state.get("human") is not None and st.session_state["human"].decision is d:
        acts.append(("Your decision", st.session_state["human"]))
    for title_, ac in acts:
        with st.container(border=True):
            st.markdown(f"**{title_}** — {(ac.chosen or '—').replace('_', ' ')} · decided by **{ac.decided_by}** · "
                        f"recommendation #{ac.recommendation_id} · decision #{ac.decision_id}")
            (st.error if ac.escalated else st.info)(ac.message)
            for n in ac.notifications:
                st.write("•", n)
            fcols = st.columns(max(len(ac.files), 1))
            mimes = {".pdf": "application/pdf", ".eml": "message/rfc822", ".json": "application/json", ".ics": "text/calendar"}
            for col, (k, path) in zip(fcols, ac.files.items()):
                pth = Path(path)
                if pth.exists():
                    col.download_button(f"⬇ {k.replace('_', ' ')}", pth.read_bytes(), file_name=pth.name,
                                        mime=mimes.get(pth.suffix, "application/octet-stream"),
                                        key=f"dl_{title_}_{k}_{pth.name}", width="stretch")
            if "outbox_eml" in ac.files and Path(ac.files["outbox_eml"]).exists():
                with st.expander("Notification e-mail"):
                    st.code(Path(ac.files["outbox_eml"]).read_text(encoding="utf-8")[:1200], language="text")


# ----------------------------------------------------------------------------- 7 Learning
with tabs[6]:
    st.markdown("**How Ward improves:** it retrains your personal glucose model after every meal, learns which "
                "actions you accept, and adapts its priorities when you overrule it.")
    contract("Input: ActionResult (+ your feedback) → Output: LearningResult (parameters before → after) → stored in "
             "long-term memory → used by Decision-making in the next cycle",
             "- **Personal rise model:** ridge regression (carbohydrate, fibre, protein, activity after the meal, "
             "breakfast) retrained every cycle; coefficient signs constrained by the knowledge graph; evaluated with "
             "leave-one-out error vs predicting the mean.  \n- **Acceptance:** Beta(a, b) per action and meal type; "
             "accepted → a + 1, dismissed → b + 1.  \n- **Policy:** your overrides move Ward's weights towards what you "
             "chose.  \n- **Why:** works with very little data (≈ 30 meals), every parameter is readable.")
    lr = cycle.learning
    st.markdown("**This cycle:** " + " · ".join(lr.changes))
    c1, c2 = st.columns(2)
    with c1:
        if lr.model_after:
            mb, ma = lr.model_before or {}, lr.model_after
            coef = pd.DataFrame({"feature": [FEATURE_LABELS[k] for k in FEATURES],
                                 "before": [None if not mb else mb["coef"][k] for k in FEATURES],
                                 "after": [ma["coef"][k] for k in FEATURES]})
            st.dataframe(coef, hide_index=True, width="stretch")
            st.caption(f"Model v{ma['version']} on {ma['n']} meals · leave-one-out error {ma['loo_mae']} mg/dL vs "
                       f"{ma['baseline_mae']} for the mean.")
    with c2:
        hist = pd.DataFrame(s.model_versions())
        if len(hist):
            hh = hist.melt(id_vars="n", value_vars=["loo_mae", "baseline_mae"], var_name="error", value_name="mg/dL")
            hh["error"] = hh["error"].map({"loo_mae": "personal model", "baseline_mae": "predict the mean"})
            st.altair_chart(alt.Chart(hh).mark_line(point=True).encode(
                x=alt.X("n:Q", title="meals learned"), y="mg/dL:Q", color="error:N").properties(
                title="Improvement over time (lower = better)"), width="stretch")
    st.markdown("---")
    f1, f2 = st.columns([1, 1.3])
    with f1:
        st.markdown("**Tell Ward how it went** (feedback on the delivered action)")
        target = st.session_state.get("human") if (st.session_state.get("human") is not None and
                                                   st.session_state["human"].decision is d) else cycle.action
        hint = st.session_state.get("feedback_hint") or {}
        st.caption(f"About: **{(target.chosen or '—').replace('_', ' ')}** ({target.decided_by})")
        with st.form(f"feedback_{cycle.raw.scenario_id}_{p.t}"):
            resp = st.radio("Response", ["accepted", "dismissed"], horizontal=True,
                            index=0 if hint.get("response", "accepted") == "accepted" else 1)
            note = st.text_input("Note (optional)", hint.get("note", ""))
            sent = st.form_submit_button("Send feedback", disabled=target.chosen is None or d.problem is None)
        if sent:
            before_state = load_state(s.ltm, s.uid)
            fb = s.feedback(target, resp, note)
            after_rank, _ = s.rank_with(cycle)
            st.session_state["feedback_result"] = (fb, before_state, after_rank)
            st.toast("Feedback stored and learned.")
    with f2:
        fr = st.session_state.get("feedback_result")
        if fr:
            fb, before_state, after_rank = fr
            for ch in fb.changes:
                st.write("•", ch)
            if d.system is not None and after_rank is not None:
                st.markdown(f"Same meal re-ranked: before **{label(d.system.recommended)}** → after "
                            f"**{label(after_rank.recommended)}**")
        st.markdown("**Same meal, model then vs now**")
        versions = s.model_versions()
        if d.problem is not None and len(versions) > 1:
            vmap = {v["version"]: v for v in versions}
            pick = st.select_slider("Model version", options=list(vmap), value=list(vmap)[0], key=f"mv_{p.t}",
                                    format_func=lambda v: f"v{v} ({vmap[v]['n']} meals)")
            then, _ = s.rank_with(cycle, model_version=pick)
            now, _ = s.rank_with(cycle)
            st.write(f"With model v{pick}: **{label(then.recommended)}** · with today's model: **{label(now.recommended)}**")
            st.caption(f"carbohydrate effect then {vmap[pick]['coef']['carbs']:+.2f} mg/dL per g · "
                       f"now {versions[-1]['coef']['carbs']:+.2f}")
        st.markdown("**Policy weights** (Ward's own priorities)")
        pw = load_state(s.ltm, s.uid).policy
        st.dataframe(pd.DataFrame({"criterion": [dss.LABELS[k] for k in pw], "default": [config.POLICY_WEIGHTS[k] for k in pw],
                                   "learned": list(pw.values())}), hide_index=True, width="stretch")
    with st.expander("Learning log (long-term memory)"):
        st.dataframe(pd.DataFrame(s.ltm.learning_history(s.uid)).drop(columns=["created_at"], errors="ignore").astype(str),
                     hide_index=True, width="stretch")


# ----------------------------------------------------------------------------- Results
with tabs[7]:
    st.markdown("**Quality evaluation** — recomputed on a fresh temporary memory (does not change yours).")

    @st.cache_resource(show_spinner="Running the evaluation (≈ 10 s) …")
    def evaluation_results():
        from ward import evaluation
        return evaluation.run()

    if st.button("Run evaluation", key="run_eval") or st.session_state.get("eval_done"):
        st.session_state["eval_done"] = True
        ev = evaluation_results()
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Scenario tests passed", f"{int(ev['suite']['pass'].sum())}/{len(ev['suite'])}")
        k2.metric(f"Rise model error, one step ahead (mean: {ev['model']['baseline_mae']})",
                  f"{ev['model']['one_step_mae']} mg/dL")
        k3.metric("Lecture 7 checks", f"{int(ev['lecture7']['match'].sum())}/{len(ev['lecture7'])}")
        k4.metric("WSM–TOPSIS agreement (E3)", f"{ev['agreement']['E3']:.0%}")
        st.dataframe(ev["suite"], hide_index=True, width="stretch")
        cv = ev["curve"].melt(id_vars="meals_known", value_vars=["model_abs_error", "baseline_abs_error"],
                              var_name="method", value_name="abs error (mg/dL)")
        cv["method"] = cv["method"].map({"model_abs_error": "personal model", "baseline_abs_error": "predict the mean"})
        st.altair_chart(alt.Chart(cv).mark_line(point=True).encode(x="meals_known:Q", y="abs error (mg/dL):Q",
                                                                   color="method:N"), width="stretch")
        c1, c2 = st.columns(2)
        c1.dataframe(ev["lecture7"], hide_index=True, width="stretch")
        c2.dataframe(ev["effects"], hide_index=True, width="stretch")
        st.caption("Per-stage time (ms): " + ", ".join(f"{k} {v}" for k, v in ev["timings"].items())
                   + " · limitations: one participant (n = 1), 30 meals, associational model, illustrative effort ratings.")
