# Cognitive Technologies and Decision Support Systems — course work (2026)

**Darkhan Omirbay**, with **Yerzen Arman** and **Beknur Yerzhanov** on the team projects.

This repository collects a full university course on how computers turn observations into useful, explainable
decisions:
- lecture notes;
- five assignments;
- endterm preparation;
- the final project.

The work follows one thread: a cognitive coach for type 2 diabetes called **Ward**, which grows from an analysis
(Assignment 1) to an architecture (2), a working prototype and web app (3), a decision lab (4) and finally a complete
cognitive system with a decision-support module (final project). Assignment 5 applies the same decision methods to
football scouting.

> **Start here:** [`theory.md`](theory.md) — the main guide to Lectures 1–9, the assignments and the final project.
> **Final project:** [Ward 2.0](final_exam/ward-final/README.md) ·
> [explanation (PDF)](final_exam/Ward2_Final_Project_Explanation.pdf) ·
> [slides (PDF)](final_exam/Ward2_Final_Presentation.pdf)

## Highlights

| Project | What it is | Stack |
|---|---|---|
| [Ward 2.0](final_exam/ward-final/) — final project | A full cognitive cycle (Perception → Attention → Memory → Reasoning → Decision-making → Action → Learning) on real CGM data, with an interactive DSS: WSM, TOPSIS, AHP, sensitivity thresholds, Monte Carlo. The human makes the final decision. 40 tests; clean installs on Python 3.11–3.14.0 | Python, Streamlit, scikit-learn, networkx, SQLite |
| [Moneyball AI](week5/moneyball-ai/) — Assignment 5 | Football scouting research: value-growth study, transfer low-minutes risk model (AUC 0.721), constrained WSM/TOPSIS shortlist dashboard | Python, DuckDB, scikit-learn, FastAPI |
| [Ward web app](week3/ward-app/) — Assignment 3 | Full-stack version of the Ward prototype: Next.js UI, FastAPI, PostgreSQL long-term memory, Redis working memory, ViT and Whisper models | Docker Compose, Next.js, FastAPI |
| [Ward Decision Lab](week4/ward_mcdm_demo/) — Assignment 4 | Multicriteria ranking of coaching actions with WSM and TOPSIS, eligibility gates and sensitivity | Python, Streamlit |
| [Endterm study app](endterm/endterm.html) | A single self-contained HTML (Russian) for phone study: Lectures 1–8, WSM tasks, a test | HTML, pandoc |

## Contents

### Theory

| File | Content |
|---|---|
| [`theory.md`](theory.md) | **Main course theory**: Lectures 1–9 connected into one process, the Assignment 4 mathematics, guides for every assignment and the final project, a glossary and review questions |
| [`lecture1/theory.md`](lecture1/theory.md) | 1 — Introduction to cognitive technologies and cognitive systems |
| [`lecture2/theory.md`](lecture2/theory.md) | 2 — Perception, attention, memory and learning |
| [`lecture3/theory.md`](lecture3/theory.md) | 3 — Knowledge representation and cognitive architectures |
| [`lecture4/theory.md`](lecture4/theory.md) | 4 — Cognitive reasoning, heuristics and biases |
| [`lecture5/theory.md`](lecture5/theory.md) | 5 — Modern cognitive AI systems |
| [`lecture6/theory.md`](lecture6/theory.md) | 6 — Decision problems and decision support systems |
| [`lecture7/theory.md`](lecture7/theory.md) | 7 — Classical multicriteria DSS: WSM, TOPSIS, WPM, AHP and sensitivity analysis |
| [`lecture8/theory.md`](lecture8/theory.md) | 8 — Decision making under risk and uncertainty |
| [`lecture9/theory.md`](lecture9/theory.md) | 9 — Intelligent DSS, multi-agent systems, optimization, scenarios and Monte Carlo |

Each lecture folder also holds the lecturer's slides, plus notebooks and self-check questions where they were
provided. Where a lecture gives calculations, the notes recompute them in Python and say so.

### Assignments

| Folder | Assignment | Our deliverables |
|---|---|---|
| [`week1/`](week1/) | **1 — Analysis of cognitive functions in a modern AI system.** Two systems analysed: Corti (AI4EMS, cardiac-arrest detection in emergency calls) and Ward | Reports and presentations (.docx/.pptx/.pdf), speech scripts, a Lecture 1 summary |
| [`week2/`](week2/) | **2 — Architecture of a cognitive system.** Seven components of Ward and the data flows between them | Revised design PDF and presentation |
| [`week3/`](week3/) | **3 — Implementing cognitive components:** perception, attention, memory and knowledge representation, three scenarios | Report and presentation; the [Ward web app](week3/ward-app/) (engine, backend, frontend) |
| [`week4/`](week4/) | **4 — Formalizing the decision and multicriteria ranking** (WSM, TOPSIS) | [Decision Lab](week4/ward_mcdm_demo/), plan, defense guide, WSM/TOPSIS maths PDF |
| [`week5/`](week5/) | **5 — AI football intelligence:** from data to transfer decisions | [Moneyball AI](week5/moneyball-ai/) research project and dashboard, presentation |

### Exams

| Folder | Content |
|---|---|
| [`lecture8/endterm_prep.pdf`](lecture8/endterm_prep.pdf) · [`RU`](lecture8/endterm_prep_RU.pdf) | Endterm preparation: theory of Lectures 1–8 with cases, and WSM with worked problems (English and Russian) |
| [`endterm/`](endterm/) | The same material as one phone-friendly HTML page; `build.py` rebuilds it from `src/` |
| [`final_exam/`](final_exam/) | Final project **Ward 2.0**: code ([`ward-final/`](final_exam/ward-final/)), submission zip, 10-slide presentation (PDF and PPTX) and its source in [`presentation_src/`](final_exam/presentation_src/), [explanation PDF](final_exam/Ward2_Final_Project_Explanation.pdf), [defense pack](final_exam/Ward2_Defense_Pack.md) and the exam brief |

Course documents: the syllabus (`eng_Syllabus_Cognitive technologies_2026.docx`) and the course PDF
(`CognitiveTechAndDecisionSupportSys_BiloshchytskaS_FULL_0001.pdf`).

## Running the projects

Each project has its own README with full instructions.

```bash
# Final project — Ward 2.0 (Python 3.11+; avoid 3.14.1)
cd final_exam/ward-final
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py                     # http://localhost:8501

# Assignment 4 — Ward Decision Lab
cd week4/ward_mcdm_demo && python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && streamlit run app.py --server.port 8504

# Assignment 3 — Ward web app (Docker)
cd week3/ward-app && cp .env.example .env    # then set the secrets described in .env.example
docker compose up --build                    # http://localhost:3100

# Assignment 5 — Moneyball AI (downloads the public data, rebuilds the database)
cd week5/moneyball-ai                        # see its README: download_data.py → pipeline → api
```

## Notes

- **Data.**
  - The Ward projects use participant 36 of **CGMacros**: Das et al. (2025), *Scientific Data 12*, 1557; PhysioNet,
    https://doi.org/10.13026/3z8q-x658; licence **CC BY-NC-SA 4.0**, non-commercial with attribution.
  - Moneyball AI downloads [dcaribou/transfermarkt-datasets](https://github.com/dcaribou/transfermarkt-datasets)
    (CC0-1.0); its 200 MB database is rebuilt by the pipeline rather than stored here.
- **Not in this repository.**
  - Virtual environments, `node_modules`, caches, generated outputs and secrets (`.env`).
  - The large submission archives: the Assignment 5 zip (284 MB, over GitHub's file limit) and the Assignment 4 zip,
    which duplicates `week4/ward_mcdm_demo/`.
- **Lecturer's materials.** The lecture slides, notebooks, self-check questions, assignment briefs, syllabus and
  course PDF belong to the course lecturer. They are kept here for study only.
- **Health disclaimer.** Ward is a research prototype, not a medical device; it gives no medication or insulin
  advice.
- **History.** The three projects with their own git history (`week3/ward-app`, `week5/moneyball-ai`,
  `final_exam/ward-final`) were imported with that history preserved.
