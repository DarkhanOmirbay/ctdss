# Verification record

Executed 14 October 2026 with Python 3.12, using the pinned dependencies in `requirements.txt` and `requirements-dev.txt`.

Command: `.venv/bin/python -m pytest tests -q` from the demo folder.

**Result: 46 passed.**

Coverage includes independent scalar calculations of WSM/TOPSIS intermediates and scores, baseline rankings, changed preferences, row/column permutations, input preservation, malformed values/schema, invalid/overflowing weights, explicit normalization, ties, constant/zero columns, zero distances, action exclusions before normalization, blocked upstream statuses, missing eligibility data, zero/one eligible option, CSV/JSON exports and Streamlit AppTest interactions (baseline, invalid weights, preference preset, safety gate, reset).

Live browser verification at `http://localhost:8504` confirmed the baseline winners (WSM: Alternative meal; TOPSIS: Water alternative), rank table, bar charts and utility heatmap. Fixed winner-card contrast after inspecting the dark-theme rendering. `preview.jpg` records the final result view. All intermediate calculation tabs are generated from the same result object as the charts and exports.

The source matrix is synthetic. These checks verify software behavior and arithmetic, not clinical effectiveness or completeness of a healthcare safety policy. No pretrained models, external services or Week 3 databases were used. Prior submissions and the assignment planning document were not modified.
