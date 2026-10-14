# Ward — personalised type 2 diabetes coaching on a cognitive architecture

Ward replays a real continuous-glucose-monitoring (CGM) recording of a person with type 2 diabetes and turns
glucose, activity, meal logs, meal photos and voice notes into safe lifestyle coaching. Every decision goes
through one explainable cycle:

**Input → Perception → Attention → Memory → Knowledge Representation → Output**

It is the working implementation of the architecture analysed in Assignments 2–3 of *Cognitive Technologies and
Decision Support Systems*, extended in Assignment 4 with a multi-criteria **Decision Lab** (WSM and TOPSIS) (Darkhan Omirbay, Yerzen Arman, Beknur Yerzhanov). Research prototype — not a medical device.

```mermaid
flowchart LR
    B[Browser] -->|session cookie| W["web · Next.js 16<br/>localhost:3100"]
    W -->|/api/* rewrite| A["api · FastAPI<br/>localhost:8010"]
    A --> E["ward engine<br/>perception · attention<br/>memory · knowledge"]
    A --> P[("PostgreSQL<br/>long-term memory, users,<br/>runs, escalations, audit")]
    A --> R[("Valkey / Redis<br/>working memory (3 h TTL),<br/>login rate limit")]
    E --> M[["Hugging Face models<br/>ViT Food-101 · Whisper tiny"]]
```

## Quick start

Requires Docker Desktop.

```bash
cp .env.example .env        # then put real secrets in .env (see the comment in the file)
docker compose up --build   # first build ~10 min (CPU PyTorch); the models (~0.8 GB) download on first start
```

Open **http://localhost:3100**. The landing page explains the project, the models it uses and how each requirement of
Assignment 3 is met; **Try the live demo** leads to the sign-in page, where the demo buttons fill in an account:

| Account | Username | Role |
|---|---|---|
| Patient (CGMacros participant 36) | `patient` | runs analyses, gives feedback, manages memory |
| Clinician | `clinician` | reviews escalations, downloads PDF summaries, reads the audit trail |

Passwords are `WARD_DEMO_PATIENT_PASSWORD` and `WARD_DEMO_CLINICIAN_PASSWORD` from `.env`.

| Service | Address | Notes |
|---|---|---|
| web | http://localhost:3100 | Next.js; proxies `/api/*` to the API |
| api | http://localhost:8010/api/docs | FastAPI + OpenAPI docs |
| db | localhost:5433 | PostgreSQL 16 (bound to 127.0.0.1) |
| redis | internal only | Valkey 8, nothing persisted |

Ports in use? Set `WARD_WEB_PORT`, `WARD_API_PORT` or `WARD_DB_PORT` in `.env`.

## Five-minute demo

1. **Patient → E1** “High-carb lunch”: Ward sees a +119 mg/dL rise and a sedentary afternoon and suggests a walk.
   Press **Dismiss** with *“I can't walk after lunch, I'm at work.”* — the barrier is stored in long-term memory.
2. **E2** “Balanced lunch”: no rise → no action.
3. **E3** “Repeat high-carb lunch” (voice note + photo): the walk is now blocked, so Ward suggests the salad bowl
   that did not raise glucose on 5 April. Open the **Knowledge** tab to see the fired rules, `Score(a)` and the graph path.
4. **E4** “Night-time low”: both sensors < 70 mg/dL → safety message and escalation. Sign in as **clinician** →
   open the escalation → **PDF summary** → **Mark reviewed** → **Audit trail**.
5. **Memory** page: working vs long-term memory, then **Forget everything**.

Also try **Live replay** (the clock advances 5 minutes per tick), your own meal photo, or a recorded voice note.

## Assignment 4 — Decision Lab

**Decision Lab** (in the menu, any signed-in user) is the multi-criteria DSS of Assignment 4. It ranks Ward's five
routine coaching actions (post-meal walk, alternative meal, meal order, smaller starch portion, water instead of a
sugary drink) on five criteria — context relevance ↑, preference fit ↑, supporting information ↑, additional time ↓,
practical effort ↓ — with the **Weighted Sum Model** and **TOPSIS**.

- Edit the matrix and the weights (presets: Baseline, Time-focused, Relevance-focused); every change is validated and
  recalculated by the Python engine (`engine/ward/mcdm`). Invalid inputs are reported per cell and nothing is ranked.
- Constraints remove actions *before* normalisation: walking feasibility, availability, explicit prohibitions, a time
  limit, and the upstream status — only a routine (coaching) situation may be ranked.
- **Link to Ward:** the situation “From your latest analysis” is derived from the patient's latest run. Ward's decision
  sets the status (a safety alert blocks the ranking), the stored barrier rules out the walk, and the perceived foods,
  expanded through the knowledge graph, decide whether a starch, a sugary drink or an alternative meal is present.
- Results: both rankings side by side, whether the winner is the same and why the methods differ, bar charts of
  both scores, a heatmap of the normalised matrix, every intermediate matrix, and CSV/JSON export.

Baseline: WSM picks the **alternative meal** (0.724), TOPSIS picks **water instead of a sugary drink** (0.691).
Time-focused weights make both pick water; relevance-focused weights make both pick the walk. The ratings are
illustrative teaching values, not measured health effects.

## Repository

```
engine/     cognitive engine (Python): perception, attention, memory, knowledge, pipeline,
            mcdm/ (Assignment 4: WSM, TOPSIS, eligibility, link to Ward's decisions),
            CGMacros participant 36 data, executed Jupyter notebook, CLI demo, tests
backend/    FastAPI service: auth, uploads, runs, memory, clinician and decision APIs, Alembic migrations, tests
frontend/   Next.js app: landing page, dashboard, result explanation, memory, Decision Lab, clinician views,
            Playwright e2e
docker-compose.yml, .env.example
```

## Development

```bash
# engine (Python 3.10+)
cd engine && pip install -r requirements.txt -r requirements-ml.txt && python -m pytest && python run_demo.py

# backend: tests use SQLite + fakeredis, models off
cd backend && pip install -r requirements-dev.txt && PYTHONPATH=../engine python -m pytest

# frontend against the dockerised API
docker compose up -d db redis api
cd frontend && npm install && npm run dev      # http://localhost:3000
npm run lint && npm test && npm run build

# end-to-end in a throwaway stack — the suite erases the demo patient's memory — with the locally installed Chrome
WARD_WEB_PORT=3200 WARD_API_PORT=8020 WARD_DB_PORT=5434 docker compose -p ward-e2e up -d --wait
(cd frontend && WARD_BASE_URL=http://localhost:3200 npm run test:e2e)
docker compose -p ward-e2e down -v
```

Schema changes go through Alembic (`backend/alembic`); `alembic check` verifies the models match the migrations.

## Security and privacy

- Passwords hashed with bcrypt; session as an httpOnly, SameSite=Lax JWT cookie; roles enforced on every endpoint.
- Failed sign-ins are throttled in Redis per account (10 per 5 min) and per client address (50 per 5 min);
  successful sign-ins never count. Audit log of logins, analyses, feedback, escalation views, PDF downloads and erasures.
- One origin for the browser (Next.js rewrites `/api`), so no CORS; security headers everywhere and a CSP in production.
- Uploads are size- and type-checked, then decoded: photos are re-encoded (EXIF/GPS removed), voice notes are
  converted with ffmpeg (no shell). Raw photos are kept only with consent; voice recordings are never stored;
  feedback text is redacted (e-mail, phone). **Forget everything** erases memory, photos and history.
- Secrets live in `.env` (git-ignored); services other than the web app are bound to 127.0.0.1.
- For a real deployment: serve over HTTPS (`WARD_COOKIE_SECURE=true`) behind a reverse proxy that overwrites
  `X-Forwarded-For` with the client address (Next.js passes the header through unchanged, so without such a proxy
  client addresses in the audit log and the per-client limit can be spoofed), remove the demo accounts, and back up
  PostgreSQL.

## Data and licence

Glucose, activity, meal records and photos: **CGMacros** — Das, A., Kerr, D., Glantz, N., Bevier, W., Santiago, R.,
Gutierrez-Osuna, R., & Mortazavi, B. J. (2025). *Scientific Data, 12*, 1557. Data set: Gutierrez-Osuna, R., Kerr, D.,
Mortazavi, B., & Das, A. (2025), PhysioNet, https://doi.org/10.13026/3z8q-x658 — CC BY-NC-SA 4.0 (non-commercial use,
attribution, share-alike). Typed text, the synthesised voice note, sleep hours and feedback are demo inputs.
Models: `nateraw/food` (ViT fine-tuned on Food-101) and `openai/whisper-tiny.en` from Hugging Face.
