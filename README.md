# Moneyball AI

An explainable football scouting project for **Assignment 5: AI Football Intelligence**. It combines a historical study of player-value changes, a transfer low-minutes risk model, and a local decision-support dashboard. The example decision is a Bologna central-midfield scouting shortlist with an assumed €10m individual fee cap.

The application uses a **1 July 2026 snapshot**, not today's squad or market. Scores support further scouting; they do not establish transfer availability or justify a purchase.

![Moneyball backtest](reports/figures/topk_backtest.png)

## What the study found

On 2024–2025 growth test snapshots, the combined model's rank correlation is **0.478**, versus **0.436** for an age baseline. Its top-50 annual hit rate is **58.3%**, compared with **38.9%** for goals+assists per €1m and **56.7%** for age alone. A hit is an observed market-value rise of at least 25%. Missing outcomes treated as misses reduce those rates to **55%, 36%, and 54%**. The edge over age is modest.

On transfer seasons 2023–2024, the corrected risk model achieves **AUC 0.721**, versus **0.606** for prior minutes. Risk means less than 30% of the destination club's observed league minutes over the following 365 days. Destination-league look-ahead was found during review and removed before these results were regenerated, without retuning.

Read the [research study](reports/research.md), [computed Bologna recommendation](reports/case_study.md), and [data audit](reports/data_quality.md) for methods, missingness and interpretation limits. Market valuations are not sale proceeds; these are not investment returns.

## Run the existing local demo

From this repository, with the data artifacts already built:

```bash
source .venv/bin/activate
python -m scout.api
```

Open [http://127.0.0.1:8005](http://127.0.0.1:8005). Startup trains the small final models from local artifacts. Inspect a squad, change constraints and priorities, compare TOPSIS with WSM, and recalculate a 20% budget cut. The API reference is at `/docs`.

## Reproduce from a fresh checkout

Python **3.12** was used for verification. Tested dependency constraints are in `constraints-tested.txt`.

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -c constraints-tested.txt -e ".[api,dev]"
python scripts/download_data.py
python -m scout.pipeline
python -m pytest -q
python -m scout.api
```

The nine compressed input tables total about 110 MB; allow several GB for the database and leakage tests. Raw data, the database, and intermediate Parquet files are excluded from Git. The downloader verifies SHA-256 against the committed manifest and fails if an upstream snapshot changes. `--force` adopts new data and requires rerunning and reviewing the study; it does not reproduce the original figures.

Individual steps are available:

```bash
python -m scout.pipeline data quality snapshots models evaluate risk case
```

`data` rebuilds the processed database: stop the demo first. `models` creates cross-fitted value-gap features; `evaluate` fits the frozen growth specification over historical time splits; `risk` rebuilds and scores transfers; `case` regenerates the recommendation. Do not use the held-out results to tune models. Hyperparameters were selected in Claude's earlier session, before the test reports; the continuation repaired methodology and reporting rather than optimising test scores.

Tests use future-record deletion, future-label scrambling, an adversarial future-destination league, known Lecture 7 arithmetic, and real HTTP workflows. The no-data subset used in CI is:

```bash
python -m pytest -q tests/test_decision.py tests/test_live.py tests/test_squad.py tests/test_api.py tests/test_download.py
```

## Docker

Build data locally first, then:

```bash
docker compose up --build
```

The container mounts `data/` and `artifacts/` read-only and binds only to localhost port 8005. Docker files are provided; the Docker runtime was unavailable during development, so the container build was not verified. The equivalent native Python server was verified.

## How the decision works

1. Filter by position, age, estimated individual fee, minimum minutes, and club exclusion.
2. Remove alternatives dominated on every criterion.
3. Use AHP judgments with a consistency check, or explicit normalised priorities.
4. Rank by TOPSIS; compare with min–max WSM. TOPSIS is not a success probability.
5. Recompute for a lower budget and sweep each weight to expose preference sensitivity.

Criteria are position-relative on-pitch output, a league-value proxy, minutes share, predicted value growth, estimated fee, and low-minutes risk. Default preferences and the budget are scenario assumptions. Wages, injuries, detailed tactics, eligibility and availability are absent. Neither the final TOPSIS ranking nor the squad need heuristic is a separately validated prediction model.

In the default case, Oisin McEntee ranks first for further scouting but has **62.9%** modelled low-minutes risk. Raising the risk priority to 45% selects Rihito Yamamoto at **29.6%** risk. Changing the candidate set can reverse rankings even when both leading players remain affordable.

## Repository map

| Location | Purpose |
| --- | --- |
| `scripts/download_data.py`, `data/raw/MANIFEST.json` | Provenance and checksum checks |
| `scout/db.py`, `onpitch.py`, `features.py`, `quality.py` | Typed joins, minute intervals, snapshots, audit |
| `scout/models.py`, `evaluate.py`, `risk.py`, `report.py` | Models, time splits, baselines and evidence |
| `scout/decision.py`, `live.py`, `squad.py` | Ranking and observed-squad audit |
| `scout/api.py`, `web/` | Local FastAPI and browser demo |
| `scout/case_study.py`, `reports/` | Generated decision and analytical write-up |
| `docs/presentation.md`, `docs/ai_disclosure.md` | Defence plan and AI-use record |
| `tests/` | Maths, leakage, validation and API checks |

## Source and attribution

Input: [dcaribou/transfermarkt-datasets](https://github.com/dcaribou/transfermarkt-datasets), published under CC0-1.0, derived from Transfermarkt. The source reports paused collection after July 2026; market valuations stop on 12 June 2026. This project uses its published files, not live scraping. IDs join players, clubs, games, transfers and valuations; no name-based matching is used.

This is scenario 3 (Moneyball 2.0) with an interactive decision layer. The assignment still requires a team of 3–4 and individual understanding. No team contribution is claimed on anyone's behalf, and no GitHub remote or publication has been created.
