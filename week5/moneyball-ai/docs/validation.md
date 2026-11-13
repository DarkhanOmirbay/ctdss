# Verification record — 1 November 2026

- Full local test suite: **68 passed**, including real-data HTTP integration, future-record/label mutations and Lecture 7 arithmetic. One upstream Starlette warning advises migrating its test client away from httpx; no tests failed.
- The corrected risk dataset and evaluation were regenerated without changing model specifications. Growth reports reused the frozen test predictions, avoiding new test-driven model selection.
- The computed Bologna case was regenerated through `python -m scout.pipeline case` and agrees with the default API shortlist.
- Local package editable installation completed successfully. The exact exercised runtime/test dependency versions are in `constraints-tested.txt`.
- Live native server health returned `ready`, July 2026 snapshot, 3,366 eligible players.
- Browser checks covered desktop and 390px viewport, default midfield search, candidate selection, evidence, budget reduction, custom priorities and an infeasible budget. Static asset paths and displayed weight shares were corrected during this check.
- JavaScript syntax, strict report JSON, `git diff --check`, and `docker compose config --quiet` passed.
- Docker execution was **not verified**: the daemon was unavailable. CI configuration is provided but no remote CI run or GitHub publication was performed.

Passing tests check specific mathematical, timing and application properties. They do not validate actual transfer prices, player availability, causal tactical fit, or future model performance. Human team verification remains to be recorded in [ai_disclosure.md](ai_disclosure.md).
