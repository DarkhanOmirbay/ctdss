# Assignment 5 defence — 14 minutes including the demo

Use these as speaking notes and a slide outline. Divide delivery across the actual 3–4-person team and record real contributions in `ai_disclosure.md`.

| Time | Slide / action | Point to explain |
| --- | --- | --- |
| 0:00–1:00 | 1. Decision, user, constraints | A sporting director needs a Bologna midfield shortlist. Assume €10m per signing, age ≤26, prior minutes share ≥50%. Historical July 2026 exercise. |
| 1:00–2:30 | 2. Data and coverage | Nine tables, stable IDs, 14 covered leagues, raw checksums, missing fees/profile values, valuations stop June 2026. Observed squad is not registration. |
| 2:30–4:00 | 3. Hypothesis and value model | Is a player cheap relative to output? Cross-fitted value residual, then ridge+boosting growth. Compare age and naive goals+assists per €1m. |
| 4:00–5:30 | 4. Time and validation | Annual as-of snapshots; 2022–23 selection, 2024–25 evaluation. Risk outcomes need 365 days, so exclude the immediately preceding season from training. Explain the corrected future-league bug. |
| 5:30–7:00 | 5. What actually worked | Growth rank correlation .478 vs .436; top-50 hits 58.3% vs naive 38.9% but age 56.7%. Missing-as-miss 55% vs 54% age. Risk AUC .721 vs .606. |
| 7:00–8:00 | 6. Decision mathematics | Constraints → dominance → AHP → TOPSIS, compare WSM, vary priorities. Weights are preferences; TOPSIS is not a probability. |
| 8:00–11:00 | Live demo | Default Bologna / Central midfield / €10m. Inspect needs, rank and risk. Show €8m scenario. Increase risk priority and normalise; explain leader changes. Try an infeasible budget and restore defaults. |
| 11:00–12:30 | 7. Recommendation | Further-scout McEntee under defaults; high 62.9% low-minutes risk prevents an automatic purchase claim. Risk-averse preferences select Yamamoto. Verify tactics, price, wages and availability. |
| 12:30–14:00 | 8. Limits and contribution | Static profile hindsight, missing outcomes, partial horizons, repeated players, no causal tactical impact, no wage data. Disclose AI and each person's actual checks. |

## Demo preparation

Run `python -m scout.api` and open `http://127.0.0.1:8005` before presenting. The figures and computed `reports/case_study.md` provide an offline fallback. Keep `reports/results.json` and `reports/risk_results.json` available for exact values and denominators. Do not rerun model selection live.

The exact 45% risk scenario in the report preserves other weights proportionally. In sliders using raw relative priorities, set approximately **16.407, 4.969, 8.607, 8.607, 16.407, 45** and normalise. Use the case-study generator for exact reproduction. Explain preference dependence rather than memorising a player's name.

## Likely individual questions

**Why not rank goals and assists?** They favour attackers and small price denominators. We compare that simple rule, account for position and minutes, and test historical outcomes. Age alone is already strong.

**How do you prevent leakage?** Dated features precede the decision; labels enter training only after their observation horizon closes. Mutation tests check those boundaries. Current static profiles remain retrospective, so we do not claim perfect point-in-time reconstruction.

**Why average ridge and boosting?** Their combination was selected on validation years. Ridge captures smoother relationships; boosting captures nonlinearities. Averaging is frozen for testing.

**Does the value gap prove mispricing?** No. It is a residual from a proxy model, and both gap and later growth share current value mathematically. It is a screening association, not causal mispricing or profit.

**What is a failed transfer?** Under 30% of destination-club observed league minutes within 365 days. This may reflect competition, injury, a loan, or a later move, not necessarily bad play.

**What if the budget falls by 20%?** The default midfield leader stays the same at €8m, but scores change with the comparison set. Rankings may reverse in other scenarios even when the former leader stays affordable.

**Why do WSM and TOPSIS disagree?** WSM sums min–max utilities. TOPSIS measures vector-normalised distance to the ideal and worst feasible alternatives. Identical weights do not imply equivalent trade-offs.

**What data would help most?** Verified historical rosters and fees/wages improve feasibility; injuries and event-level passing/pressing/defensive actions improve football fit. A later season untouched by development improves evaluation.

**What did you do yourself?** Answer using your actual verification record. AI-generated code is not evidence of a team member's independent contribution.
