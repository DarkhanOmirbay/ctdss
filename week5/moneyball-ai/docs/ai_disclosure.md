# AI use and human verification record

Claude Code created the initial data pipeline, features, growth and transfer models, evaluations and partially completed decision layer. Codex continued that local session, repaired the decision layer, audited the methodology, built the local API/dashboard, and generated the research and defence materials. Code and prose are substantially AI-assisted.

Inputs included the Assignment 5 brief, the project's Lecture 7 material, repository code, local Claude session history, the published Transfermarkt dataset and its schemas, and computed metrics. No private club scouting data, wages, medical records or proprietary tactical data were supplied. The instruction was to complete Assignment 5 as a reproducible project with a demo and baseline comparisons.

Verification performed by the coding agents:

- Checked joins and date windows in code and examined data-quality counts.
- Recomputed Lecture 7's supplier example for WSM, TOPSIS and AHP.
- Tested that deleting future match records or scrambling unavailable labels does not change earlier features/predictions.
- Found and corrected the use of a future destination league in risk features; regenerated risk results without tuning after viewing test outcomes.
- Tested API validation, JSON serialization, empty feasible sets, and real-data shortlist requests.
- Generated the case-study numbers from model output rather than entering them manually.
- Kept missing outcomes, limited coverage, static profile hindsight, and uncertainty visible in the report.

These checks do not constitute independent human replication. AI agents can share mistaken assumptions. A synthetic failure definition, market-value proxies, short test history, and missing tactical/financial variables constrain the recommendation.

## Team verification to complete before submission

No student's independent work is invented here. Each member should replace the blank fields below with a truthful record after performing the work.

| Team member | Actual contribution | Independently reproduced check | Evidence/date |
| --- | --- | --- | --- |
| To be completed | | | |
| To be completed | | | |
| To be completed | | | |
| Optional fourth member | | | |

Suggested independent checks: run the full pipeline; calculate one TOPSIS row by hand; trace one transfer's prior feature window and later outcome; reproduce the missing-as-miss hit rate; change budget or risk weight and explain the result. Do not report these as completed until a person actually performs them.
