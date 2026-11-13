# Ward Decision Lab — Assignment 4

A standalone Streamlit DSS for comparing **eligible routine coaching actions** with WSM and TOPSIS. Python 3.12; synthetic teaching data. It does not predict medical benefits or connect to the Week 3 application, memory, models or clinical services.

## Run

From this folder:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m streamlit run app.py --server.port 8504
```

Open http://localhost:8504. Port 8504 keeps this demo separate from the existing Ward web stack. To stop it, press Ctrl+C in the server terminal. Runtime-only installation can use `requirements.txt`. Dependencies are pinned to the versions used during implementation; no API keys or model downloads are needed.

## Decision description — Task 4.1

**Decision maker:** the user choosing which routine suggestion to consider. **Objective:** balance context relevance, preference fit, supporting information, additional time and practical effort among feasible options. The final choice remains with the user.

**Classification:** semi-structured problem (human judgment supplies context/ratings/preferences; algorithms calculate ranks). Primarily model-driven DSS, with knowledge-driven eligibility checks. Deterministic scores under fixed assumptions do not imply certain real-world consequences.

The fictional baseline lunch includes starch, separable meal components and a sugary drink. Walking, an acceptable alternative meal and water are available. Every value below, including minutes, is illustrative.

| Option | Relevance ↑ | Preference ↑ | Support ↑ | Time minutes ↓ | Effort ↓ |
|---|---:|---:|---:|---:|---:|
| A1 Post-meal walk | 9 | 6 | 7 | 15 | 6 |
| A2 Alternative meal | 8 | 9 | 8 | 10 | 5 |
| A3 Meal order | 7 | 7 | 5 | 2 | 2 |
| A4 Starch portion | 8 | 5 | 6 | 1 | 4 |
| A5 Water alternative | 6 | 8 | 6 | 1 | 1 |
| **Weight** | **0.30** | **0.25** | **0.20** | **0.15** | **0.10** |

All non-time criteria use 0–10 points. Relevance, preference and support are benefits; time and effort are costs. Support means available information about applicability, not efficacy/probability. Effort measures complexity excluding elapsed time. Weight priorities emphasize the situation and willingness, followed by information and burden; total is 1.

Possible consequences/tradeoffs: walking uses time and feasible mobility; a meal alternative uses ingredients/preparation; meal order needs suitable components/timing; starch adjustment needs an applicable component and may affect satisfaction; a drink substitution needs an actual sugary drink and available water. No health effect is promised.

**Constraints:** only a `routine_eligible` scenario may be ranked. Safety alert, confirmation required, insufficient data and no-action statuses block all ranking. Missing status/eligibility data fails validation. Walking feasibility, option applicability/availability, explicit prohibitions and optional maximum time exclude actions **before** normalization. Preference alone is a score, not a hard prohibition. This is a demonstration contract, not a complete clinical safety system.

The detailed course/assignment review and formal specification remain in [assignment4_plan.md](../assignment4_plan.md).

## Workflow — Task 4.2

1. Select a scenario in the sidebar; inspect the raw matrix and criterion metadata.
2. Edit scores and weights, or select Baseline / Time-focused / Relevance-focused.
3. Adjust applicability, prohibitions and optional time limit.
4. Results recalculate immediately on each committed edit. Invalid edits remove the current ranking; weights with materially incorrect sums are never silently repaired. “Normalize entered weights” is explicit.
5. Inspect both rankings, score bars and the utility heatmap. Open calculation tabs for every intermediate matrix.
6. Download CSV (all actions, inputs, exclusions and scores/ranks) or JSON (full-precision inputs, scenario, weights, policy and intermediate calculations).

**UI implementation choice:** immediate validated recalculation replaces the plan's explicit apply form. Each Streamlit rerun produces one consistent calculation snapshot, so tables/charts/exports agree and invalid edits cannot leave an old winner visible. No persistent user data is written.

### Methods and numerical policy

WSM uses min–max utility: `(x−min)/(max−min)` for benefits, `(max−x)/(max−min)` for costs. Weighted contributions sum to the score. Constant columns receive utility 0.5 and retain their weights.

TOPSIS divides raw columns by their Euclidean norms, applies weights, takes maximum benefit/minimum cost as ideal best (opposite for worst), then computes Euclidean distances `D+`, `D−` and `C=D−/(D++D−)`. It does **not** reuse WSM normalization. Zero norms produce zero columns; total distance ≤1e−15 gives C=0.5. Constant columns add no distance.

Scores use full precision internally. Ties within 1e−9 of the group's highest score receive competition ranks (1,1,3), with ID sorting inside ties. A near-one weight sum within 1e−9 is canonicalized; other incorrect sums fail. Negative/nonfinite/all-zero weights fail. Missing, nonnumeric, infinite, boolean and out-of-bounds matrix values fail with row/criterion messages. No imputation.

Zero eligible options: no ranking. One eligible option: both scores 0.5/rank 1, explicitly labeled as the only option rather than a demonstrated winner. Removing options changes extrema/norms/ideals and may change rankings.

### Baseline and sensitivity results

| ID | WSM score | WSM rank | TOPSIS score | TOPSIS rank |
|---|---:|---:|---:|---:|
| A1 | 0.495833 | 3 | 0.309256 | 5 |
| A2 | 0.723571 | 1 | 0.513971 | 4 |
| A3 | 0.444286 | 5 | 0.654345 | 2 |
| A4 | 0.456667 | 4 | 0.612638 | 3 |
| A5 | 0.504167 | 2 | 0.690744 | 1 |

WSM selects A2; TOPSIS selects A5. WSM stretches each observed criterion range to 0–1, rewarding A2's strong preference/support. TOPSIS preserves different relative column spreads and uses weighted Euclidean geometry; A5's low time/effort places it nearer the ideal. Equal nominal weights do not mean equal tradeoffs between the methods. Neither ranking proves which action improves health; do not average method scores.

Time-focused weights `(0.10,0.10,0.10,0.50,0.20)` select A5 in both methods. Relevance-focused weights `(0.70,0.10,0.10,0.05,0.05)` select A1 in both. The UI exposes these presets and allows inspection of lower-rank disagreements.

## Verify

```sh
python -m pytest tests -q
```

Tests cover an independent scalar oracle for intermediate matrices, baseline ranks, changed weights, row/column permutations, input preservation, invalid inputs/weights/schema, ties, constant/zero columns, zero distances, eligibility, safety gates, zero/one-option outcomes, exports and Streamlit application interactions. UI tests use Streamlit AppTest; they do not reset any Week 3 memory. See `VERIFICATION.md` for the run record.

## Files and requirement coverage

| Requirement | Implementation |
|---|---|
| Problem formalization, ≥5 alternatives/criteria, units/directions, constraints/consequences | This README, in-app Task 4.1 panel, data fixtures, full plan |
| Python/pandas input and validation | `data_io.py`, `validation.py`, `data/` |
| Constraints before ranking | `eligibility.py` |
| Normalization, WSM, TOPSIS, ties and comparison | Pure functions in `model.py` |
| Editable interface, recalculation, intermediate tables | `app.py` |
| ≥2 visualizations | WSM/TOPSIS bar charts and utility heatmap |
| Reproducible calculations and edge cases | `tests/`, pinned requirements |
| Portable results | CSV and full calculation JSON downloads |

No new report PDF or slide deck is included; the brief does not explicitly require them. The existing Week 1–3 submissions are unchanged.
