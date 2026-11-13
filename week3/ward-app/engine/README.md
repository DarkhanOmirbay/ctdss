# Ward — cognitive prototype (Practical Assignment 3)

**Team:** Darkhan Omirbay · Yerzen Arman · Beknur Yerzhanov — Cognitive Technologies and Decision Support Systems

Ward is the personalised type 2 diabetes coaching system analysed in Assignment 2. This prototype implements
four cognitive functions and links them in one cycle:

```
Input → Perception → Attention → Memory → Knowledge Representation → Output
```

It replays the real recording of one CGMacros participant (61-year-old man with type 2 diabetes) as if it were
arriving live, and turns glucose, activity, meal logs, text, meal photos and voice notes into a coaching message,
a request for more data, or a summary for professional review.

This folder is the engine on its own (library, notebook, command-line demo). The web app that serves it —
FastAPI, PostgreSQL, Redis and a Next.js front end — is described in the [repository README](../README.md).

## Quick start

Python 3.10 or newer (tested with 3.12). From this folder:

```bash
uv venv --python 3.12 .venv && source .venv/bin/activate   # or: python3.12 -m venv .venv
uv pip install -r requirements.txt                          # core (or: pip install -r requirements.txt)
uv pip install -r requirements-ml.txt                       # optional: photo + voice models

python run_demo.py                                          # five scenarios end to end in the terminal
jupyter notebook notebooks/Ward_Assignment3_Demo.ipynb      # module-by-module walkthrough (already executed)
python -m pytest -q                                         # engine tests: Assignment 3 + Assignment 4 (59 tests, ~2 s)
```

`python run_demo.py --no-models` skips the photo and voice models. Every run of `run_demo.py` and of the notebook
starts from an empty long-term memory, so the results are reproducible.

## Where each requirement is implemented

| Assignment 3 requirement | Code | Notebook section |
|---|---|---|
| Load a dataset, initial processing | `ward/data.py` (`load_cgmacros`, `GlucoseReplay`) | 1 |
| Perception: features, entities, signals, justification | `ward/perception.py` (`clean_glucose`, `meal_response`, `parse_text`, `recognize_meal_photo`, `transcribe_voice`, `perceive`) | 2 |
| Attention: criterion, ranking, high vs low comparison | `ward/attention.py` (`attend`, `score_meal`, `anomaly_scores`) | 3 |
| Short-term memory (Python structures) | `ward/memory.py` (`ShortTermMemory`, `deque`) | 4 |
| Long-term memory (SQL), write + retrieve, persistence | `ward/memory.py` (`LongTermMemory`, SQLAlchemy Core) → `outputs/ward_memory.db` here, PostgreSQL in the web app | 4 |
| Stored information changes a later decision | E1 feedback → E3 (`knowledge.r_preferences`, `r_personal_evidence`) | 4, 6 |
| Data needing consent + protection measure | `memory.SENSITIVE_WITHOUT_CONSENT`, `redact`, `consent_media` | 4 |
| Knowledge representation: ≥ 3 entities, relations, ≥ 3 rules/queries, visualisation | `ward/knowledge.py` (10 entity types, 12 relation types, 11 rules, 5 queries), `ward/viz.py` | 5 |
| Integration, ≥ 3 examples with the six required items | `ward/pipeline.py` (`WardPipeline.run`, `summary_table`), `data/demo_inputs/scenarios.json` | 6 |

## The five demo scenarios

| | Situation | What Ward does |
|---|---|---|
| E1 | 93 g-carb burrito lunch, +119 mg/dL, sitting afterwards | suggests a 10–15 min walk; the persona dismisses it ("I'm at work") |
| E2 | salad bowl without rice or tortilla, no rise | nothing to act on → no action |
| E3 | burrito lunch again, +82 mg/dL (voice note + photo) | memory: walking is blocked, the salad bowl worked → suggests the salad bowl instead |
| E4 | night-time low confirmed by both sensors, "sweaty and shaky" | safety message, coaching paused, clinician summary (PDF) |
| E5 | Dexcom offline, backup sensor reads 59 mg/dL | cannot verify → asks for a fingerstick check |

For the live demo in the web app, run E1, press **Dismiss** with a comment, then run E3 and the advice changes.

## Project structure

```
engine/
├── ward/
│   ├── config.py       thresholds and paths
│   ├── data.py         Input: CGMacros import, persona, live replay
│   ├── lexicon.py      vocabulary shared by Perception and Knowledge
│   ├── perception.py   Perception
│   ├── attention.py    Attention / selection
│   ├── memory.py       short-term and long-term memory, privacy
│   ├── knowledge.py    knowledge graph, rules, inference, action ranking
│   ├── pipeline.py     integration and output (messages, clinician summary)
│   ├── viz.py          figures
│   └── mcdm/           Assignment 4: validation, eligibility, WSM, TOPSIS, ranking, exports,
│                       context.py (decision context derived from a Ward analysis)
├── data/
│   ├── cgmacros/       CGMacros-036.csv, bio_036.csv, photos/ (resized to 768 px)
│   ├── demo_inputs/    scenarios.json, voice note (.wav) + transcript
│   └── mcdm/           Assignment 4 decision matrix, criteria and example situations
├── notebooks/Ward_Assignment3_Demo.ipynb
├── outputs/            ward_memory.db, clinician_summary_E4.pdf, knowledge_graph_E3.png (generated, git-ignored)
├── run_demo.py         command-line demo
└── tests/            test_ward.py (Assignment 3), test_mcdm_*.py (Assignment 4)
```

## Data and models

* **CGMacros** — Das, A., Kerr, D., Glantz, N., Bevier, W., Santiago, R., Gutierrez-Osuna, R., & Mortazavi, B. J. (2025).
  CGMacros: A pilot scientific dataset for personalized nutrition and diet monitoring. *Scientific Data, 12*, 1557.
  Data set: Gutierrez-Osuna, R., Kerr, D., Mortazavi, B., & Das, A. (2025). *CGMacros* (version 1.0.0). PhysioNet.
  https://doi.org/10.13026/3z8q-x658 — licence CC BY-NC-SA 4.0 (non-commercial use with attribution).
  Only participant 36 is included (dates are shifted by the dataset authors). Photos were resized to 768 px.
* **Demo inputs** — typed text, sleep hours and feedback were written by the team to match each photographed meal.
  The voice note was synthesised with macOS text-to-speech.
* **Models** (optional, downloaded from Hugging Face on first use) — `nateraw/food` (Vision Transformer fine-tuned
  on Food-101) and `openai/whisper-tiny.en`.

## Limitations

Replayed data cannot react to advice; one persona; hand-set thresholds and weights; the photo model was trained on
restaurant dishes; the voice note is synthetic; no clinical validation. Ward is a research prototype, not a medical
device, and it never gives medication or insulin advice.
