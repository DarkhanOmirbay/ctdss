# Moneyball AI: evidence for a scouting decision

Assignment 5 — Scenario 3, Moneyball 2.0, with a decision-support prototype. Analysis date: 1 November 2026. Recommendation snapshot: **1 July 2026**. Results below are calculated from the frozen local dataset; this is a historical academic exercise.

## 1. Problem and decision

Can performance and context identify affordable players whose subsequent market-value growth exceeds simple scouting baselines? More specifically, does a negative **value gap**—a player valued below what comparable performance predicts—contain information beyond the familiar advantage of youth?

The decision maker is a sporting director choosing whom to investigate further. The demonstration mandate is a **central midfielder for Bologna**, with an assumed individual fee of at most **€10 million**, age at most **26**, and at least **50% of available league minutes** in the previous year. These are project assumptions, not Bologna's disclosed budget or recruitment strategy. The audit flags midfield renewal but does not establish it as the club's greatest need; the goalkeeper line has a higher heuristic need score.

The deliverable combines historical prediction tests, a transfer low-minutes classifier, and an interactive shortlist. It supports a single-position scouting decision; it does not optimise an entire transfer portfolio or authorise a purchase. The generated [Bologna case study](case_study.md) contains the actual candidates, alternatives and sensitivity scenarios.

## 2. Data, provenance and preparation

The source is the open [dcaribou/transfermarkt-datasets repository](https://github.com/dcaribou/transfermarkt-datasets), which distributes Transfermarkt-derived records under its stated CC0 licence. The assignment permits alternative open sources. We use nine related tables: competitions, clubs, club games, players, games, appearances, valuations, transfers and game events. No FIFA game ratings or identity-matching across unrelated providers are used.

The upstream collection was paused on **6 July 2026**. Our download was on 1 November; a later download date does not make the observations current. Games extend to 6 July, valuations to 12 June, and some leagues have earlier coverage endpoints. The [download manifest](../data/raw/MANIFEST.json) records file sizes and SHA-256 hashes. Raw files and generated modelling artifacts stay outside Git; the downloader and pipeline rebuild them.

| Table | Raw rows | Retained rows |
| --- | ---: | ---: |
| Players | 50,149 | 50,149 |
| Games, all covered competitions | 88,958 | 88,958 |
| Appearances | 1,894,350 | 1,894,347 |
| Market valuations | 656,301 | 656,300 |
| Transfers | 175,165 | 174,645 |

Joins use source `player_id`, `club_id`, `game_id` and `competition_id`, combined with explicit date windows. Fourteen first-tier domestic leagues have appearance coverage. Appearances with zero minutes and a zero valuation are removed; exact duplicates are removed during cleaning. The transfer cutoff excludes 520 records dated beyond the frozen collection endpoint. Missing transfer fees remain missing: 61,518 transfers have no reported fee, while 95,580 have a zero fee, including free moves and loans. The risk study consequently concerns paid transfers, not the entire market.

Profiles lack birth dates in 49 cases, positions in 586, foot information in 5,893 and height in 4,365; 13 heights are flagged as implausible. Missing birth dates or positions exclude players from the growth modelling sample. Ridge regression imputes numeric values using training medians; boosting handles missing numeric inputs; the risk logistic pipeline also uses missingness indicators and categorical imputation. The [quality audit](data_quality.md) retains these diagnostics rather than presenting the data as error-free.

For each 1 July snapshot, features aggregate the preceding 365 days, with the preceding window providing trends. Eligibility requires **900 league minutes**, a market value of at least **€200,000**, a plausible age of **17–34**, and a known position. There are 37,282 historical player-year rows across 2015–2025, plus 3,366 eligible players in the July 2026 pool. Players can appear in several years.

Goals and substitutions reconstruct goal difference while a player was on the pitch. Goal-event totals match final scores in 99.94% of covered league games since 2015; incomplete games are excluded from on-pitch rates. This adds context for defenders and goalkeepers, but is not an individual causal contribution measure.

## 3. Methods and information boundaries

### Value gap and growth

A gradient-boosting model estimates `log10(current market value)` from age, position, foot, height, minutes, scoring rates, on-pitch and on/off goal difference, club results and league context. League level is the median log value of regular players in that league, so it is a **market-based proxy**, not an independent sporting rating. Five-fold cross-fitting within each snapshot year prevents a player's own target row from being fitted when producing that row's fair-value prediction.

`value_gap = log10(observed value) − predicted log10(value)`

A negative gap means relatively inexpensive compared with this model's peers. It is not evidence that a quoted asking price is a bargain. The growth target is:

`growth = log10(value_next / value_at_snapshot)`

`value_next` is the latest recorded valuation **more than 120 and at most 365 days** after the snapshot. The model therefore predicts a valuation update within roughly a year, not a fixed-date sale. In the test sample, observed lags range from 128 to 364 days, with a median of 336. The 2025 cohort also has less than a full calendar year of source coverage.

The final growth predictor averages ridge regression and histogram gradient boosting. Ridge offers a regularised linear comparison; boosting can model nonlinear age, price and performance relationships. Their average was selected during validation. Inputs add current value, value momentum, distance from the historical peak and the cross-fitted gap. Baselines include zero change, median growth by age and position, and a naive ranking of goals plus assists per 90 per €1 million.

For scoring year **Y**, growth training uses only snapshots **before Y** with observed outcomes. Validation years are **2022–2023**; test years are **2024–2025**. Walk-forward training advances between test years, so the 2025 model can use completed 2024 outcomes. Hyperparameters are not selected on test results. The July 2026 demonstration then trains on available historical outcomes; its recommendations are deployment outputs, not another measured test result.

### Transfer low-minutes risk

The risk sample contains **7,068 paid moves**, from 1 July 2015 through 30 June 2025, into clubs with destination league observations. A failure label means the player receives **under 30% of the destination club's observed league minutes during the following 365 days**. It measures low usage, which can reflect injury, competition or another move; it is not a complete definition of an unsuccessful transfer.

Features include prior minutes and output, fee and dated fee-to-value ratio, league and club steps, established positional rivals, recent moves and winter-window status. About 40.7% of transfers lack prior covered-league appearances, represented through missing values and a coverage indicator. Logistic regression and boosting probabilities are averaged. The baseline uses previous minutes share alone.

For season **S** (July–June), training stops at **S−2**, ensuring complete outcome windows before that season begins. Validation is season **2022**; testing uses **2023–2024**. An audit found that the initial implementation inferred destination league from future matches. This was corrected to the last covered league observed **before signing**, leaving it missing when unavailable. The dated valuation history also replaced an undated transfer-row estimate. Risk results were rerun with the existing model specifications, **without retuning**. The corrected test AUC below replaces the earlier 0.730 result.

## 4. Results and uncertainty

The growth test contains **6,691 rows**, of which **6,230 have outcomes** and **461 do not**. Regression metrics use known outcomes. Spearman correlation is calculated within each year and averaged.

| Growth method | MAE, log10 units ↓ | R² ↑ | Spearman ↑ |
| --- | ---: | ---: | ---: |
| Zero change | 0.1674 | −0.0356 | Undefined |
| Age/position curve | 0.1461 | 0.1684 | 0.4361 |
| Ridge | 0.1447 | 0.2157 | 0.4691 |
| Boosting | 0.1439 | 0.2188 | 0.4737 |
| Final average | **0.1435** | **0.2244** | **0.4778** |

For the scouting backtest, each year we select the top 50 players aged at most 26 and valued at most €15 million. This evaluation pool differs from the narrower Bologna mandate. A hit is an observed valuation rise of at least 25%. Rates below average the two annual results.

| Selection method | Hit rate, known outcomes | Missing outcomes treated as misses |
| --- | ---: | ---: |
| Final average | 58.26% | 55.00% |
| Age/position curve | 56.73% | 54.00% |
| Naive scoring/price rating | 38.86% | 36.00% |
| Whole affordable pool | 38.69% | 36.42% |

The improvement over naive scouting is substantial in this sample; the advantage over the age baseline is **modest**. Boosting alone has a higher test hit rate than the selected average, but we retain the validation-selected specification. Mean value changes are sensitive to large increases in cheap players and are not portfolio investment returns. See the [top-50 comparison](figures/topk_backtest.png) and [growth calibration plot](figures/calibration.png).

After subtracting the age baseline, value gap correlates negatively with subsequent growth: **Spearman −0.126**. The ordinary row-level p-value is approximately `1.86 × 10^-23`; however, repeated players violate independence, and gap and growth share a current-value term. This association can reflect regression to the mean and measurement error as well as useful scouting information. It does not establish causal mispricing. The [decile plot](figures/gap_deciles.png) shows the relationship. Bootstrap intervals in [results.json](results.json) are exploratory, conditional on two observed test years and available outcomes, not proof of a repeatable financial advantage.

| Risk method, 2,177 test transfers | AUC ↑ | Brier ↓ |
| --- | ---: | ---: |
| Previous-minutes baseline | 0.6062 | 0.2370 |
| Final average, corrected | **0.7214** | **0.2082** |

Overall low-minutes incidence is **42.54%**. Excluding the highest-scored fifth leaves **34.29%** incidence among retained transfers; the excluded fifth has **75.46%** incidence. This is a ranking diagnostic, not the causal effect of cancelling those transfers. Calibration is imperfect: the lowest-risk fifth predicts 13.23% but experiences 19.27%. [Risk calibration](figures/risk_calibration.png) and [risk_results.json](risk_results.json) show all quintiles.

## 5. Decision layer and recommendation

Hard position, budget, age and minutes constraints apply first. Pareto-dominated alternatives are then removed. Six criteria balance output, league level, minutes reliability and predicted value growth against assumed fee and low-minutes risk. AHP derives weights from explicit project judgments; its default consistency ratio is 0.0022. These priorities were not elicited from Bologna staff. TOPSIS uses vector normalisation; WSM uses min–max normalisation because growth may be negative. Scores are relative preferences, not success probabilities.

The Bologna mandate yields 112 feasible candidates and 74 nondominated alternatives. **Oisin McEntee** heads the default further-scouting list, but has **62.9% estimated low-minutes risk**. Cheapness and upside compensate for risk in the default ranking, so this is not an unconditional buy recommendation. Raising the risk weight from 23% to 45% selects **Rihito Yamamoto**, at 29.6% estimated risk. A 20% budget cut leaves the default leader unchanged. The [case study](case_study.md) explains the alternatives and assumptions.

The next action is targeted scouting and verification of tactical role, health, eligibility, availability, wages and negotiated price. Fees here equal market values by assumption; wage and transaction costs are absent. Goal difference reflects teammates and opponents; the data lacks passing, pressing and defensive-action detail. Positions, foot and height come from current profiles, so historical snapshots retain retrospective metadata limitations. Coverage is selective: 87 risk observations contain fewer than ten destination games, and missing outcomes may be systematic. None of these uncertainties can be removed by a higher TOPSIS score.

Tests mutate future records and labels, verify the signing-date league boundary, and reproduce Lecture 7 calculations. AI assistants helped design, implement, audit and explain the project using the assignment, local data and code. Generated claims were checked against computed artifacts and tests. Team members must still independently verify the interpretation, disclose their actual contributions and be able to explain or change the parameters during the defence.
