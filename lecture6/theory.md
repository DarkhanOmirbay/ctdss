# Lecture 6 — Decision problems and decision support systems

## Sources and reading map

Both supplied presentations are combined here. Slide numbering restarts in each deck.

| Source | Slides | Coverage |
|---|---:|---|
| `Lecture  6_1.pptx` | 1–6 | Decision, decision process, decision maker, individual and group decisions |
| Same | 7–12 | Problem structure: objectives, alternatives, criteria, constraints |
| Same | 13–17 | Consequences and degrees of knowledge about outcomes; closing credits |
| `Lecture  6_2.pptx` | 1–9 | Certainty, risk, uncertainty; structuredness |
| Same | 10–21 | Decision stages, Simon model, DSS architecture |
| Same | 22–31 | DSS types, history, modern systems, analytics levels |
| Same | 32–40 | Traffic and supplier examples, interactive preferences |
| Same | 41–47 | DSS versus agents; error sources |
| Same | 48–56 | Historical failure examples and lessons |
| Same | 57–60 | End-to-end diagram, university case and questions, credits |

All slides were read in order using extracted text and rendered slides, including image-only diagrams. There is no supplied Lecture 6 notebook or separate self-check document. The eight university-case questions are answered below. The root English syllabus and scanned 15-page course syllabus support the course context; the root PDF is a syllabus, **not a full textbook**. Textbooks named in its bibliography were not supplied.

## 1. What constitutes a decision?

A **decision** selects an action from alternatives to achieve an objective. A **decision process** includes identifying the problem, collecting information, constructing alternatives, evaluating consequences, choosing, implementing, and reviewing results. A selected city is a decision result; researching markets and comparing cities is the process (6_1, slides 2–4).

The **decision maker (DM)** is a person or group with authority and responsibility for the choice. A model can recommend, but the recommendation does not itself establish accountability. Examples include a manager, doctor, investor, or government body (slide 5).

An **individual decision** has one accountable chooser. A **group decision** involves multiple participants, possibly with different information, interests, values, and voting or negotiation procedures (slide 6). **Correction:** one decision maker can still consider many criteria. The number of decision makers and the number of criteria are independent dimensions.

The central diagram on slide 7 surrounds the decision problem with seven connected elements:

- **Objective:** what the decision should accomplish.
- **Alternatives:** available actions or options.
- **Criteria:** dimensions used to evaluate alternatives.
- **Constraints:** conditions an acceptable option must satisfy.
- **Consequences:** outcomes that follow from a choice.
- **Decision maker:** who chooses and accepts responsibility.
- **Information:** evidence available for the evaluation.

This diagram is a checklist: an attractive scoring formula cannot repair an undefined objective or missing alternatives.

## 2. Objectives, alternatives, criteria, and constraints

An objective expresses the intended result: higher profit, shorter delivery time, better service, or improved resource use (6_1, slide 8). An alternative is a distinct feasible course of action. The data-center example compares Astana, Almaty, Karaganda, and Shymkent (slide 9).

A criterion is a measurable or explicitly rated attribute. **Benefit criteria** are preferred larger; **cost criteria** are preferred smaller. In the data-center example, electricity and land cost are costs, infrastructure reliability and specialist availability are benefits, and natural-disaster exposure is a cost (slide 10). The car example adds price, safety, fuel consumption, comfort, and environmental impact (slide 11). These attributes use different units and conflict, which motivates multicriteria decision making (**MCDM**).

A **constraint** sets a limit rather than merely making an option less attractive: budget, deadline, legal eligibility, equipment availability, data availability, or environmental restrictions (slide 12). First establish the feasible set, then rank its members. A high score on convenience should not compensate for violating a hard safety rule.

**Supplementary distinction:** an objective states what matters; a criterion operationalizes one part of it; a weight represents its relative importance in a specific mathematical model. A rating of 8/10 must have a defined interpretation. It is not automatically an observed probability or an 80% improvement.

## 3. Consequences and uncertainty

Consequences can be known, probabilistic, partially known, or largely unknown (6_1, slides 13–16). Raising a price by 10% does not imply profit rises by 10%: volume, customer behavior, competitors, and costs can change.

| Situation | Available knowledge | Suitable response discussed in the lecture |
|---|---|---|
| Certainty | Outcomes treated as known under assumptions | Deterministic comparison or optimization |
| Risk | Outcomes and probabilities are specified | Expected-value analysis, reserves, risk analysis |
| Partial knowledge | Some forecasts exist; important behavior remains unknown | Scenarios and flexible decisions |
| Deep uncertainty | Outcomes or credible probabilities are unavailable | Experiments, learning, staged commitments |

The fixed 12% deposit example illustrates a *contractual calculation under assumed conditions*, not a real-world guarantee that all risks vanish. Insurance illustrates probabilistic outcomes. Advertising with unknown competitor reactions illustrates partial information; a novel startup illustrates substantial uncertainty.

In 6_2, slide 3, a market scenario has probabilities 0.4, 0.4, and 0.2, with respective profits 30, 10, and −15 million. The expected value is

$$
E[X]=\sum_s p_s x_s=0.4(30)+0.4(10)+0.2(-15)=13\text{ million}.
$$

Here $p_s$ is scenario probability, $x_s$ its payoff, and $\sum p_s=1$. **Calculated result:** 13 million is an average over the assumed distribution, not a promised realized payoff. Risk tolerance and downside constraints can change the choice even when one option has the highest expectation.

## 4. Structuredness is a different classification

A **structured problem** has well-defined inputs, rules, and procedures: payroll calculations or ordering when stock falls below a threshold. A **semi-structured problem** mixes a formal model with human judgment: a credit model produces a risk estimate of 0.27, while an accountable person considers additional evidence. An **unstructured problem** lacks an agreed complete procedure, such as strategy or public-policy design (6_2, slides 5–9).

Structuredness concerns how well the decision procedure is specified. Certainty concerns knowledge of consequences. A highly structured probabilistic calculation is possible; these axes must not be confused. The printed 0.27 credit risk is an illustrative model output, not a validated probability supplied with a dataset.

## 5. The decision cycle and Simon's model

The process is iterative, not a one-way pipeline (6_2, slides 10–13):

1. **Intelligence:** recognize and investigate the problem; collect relevant evidence. Here “intelligence” means problem discovery, not IQ.
2. **Design:** construct alternatives, criteria, and models of their consequences.
3. **Choice:** compare feasible alternatives and select one.
4. **Implementation and feedback:** act, observe results, and revise the framing or model when needed.

For opening a university program, intelligence includes labor-market demand, salaries, competitors, and student interest. Design compares AI Engineering, Data Science, Cybersecurity, and AI in Business, including staffing and costs. Choice balances those attributes. Implementation recruits staff and students; feedback compares actual outcomes with assumptions.

**Data ≠ decision** (slide 14). Raw counts require relevance filtering, interpretation, objectives, a model, and an accountable choice.

## 6. DSS architecture and terminology

A **decision support system (DSS)** is an interactive information system that helps people address decision problems. It combines data, models, knowledge, and an interface while preserving the decision maker's role (slides 15–21).

The architecture diagram places the DM and interface in contact with three resources:

- **Data subsystem:** internal ERP, CRM, finance, production, and sales records; external markets, weather, public statistics, news, social data, and satellite observations. ERP means enterprise resource planning; CRM means customer relationship management.
- **Model subsystem:** statistics, optimization, forecasting, machine learning (ML), Monte Carlo simulation, and MCDM. Model outputs depend on assumptions and input quality; computation is not universally instantaneous.
- **Knowledge subsystem:** expert rules, regulations, ontologies, and experience. The slide's age-and-complication rule is a schematic rule example, **not clinical guidance**.
- **Interface:** dashboards, maps, recommendation explanations, and natural-language interaction. It must expose relevant assumptions and allow inspection or adjustment.

A model is an executable abstraction of a problem. Knowledge can encode explicit relationships and rules that a statistical model alone does not express. An interface makes those resources usable in a decision process.

## 7. Five DSS orientations

| Type | Main resource and operation | Lecture example |
|---|---|---|
| Data-driven | Query, aggregate, explore historical data | Sales fall 18%; drill down region → city → store → category → product |
| Model-driven | Simulate or optimize alternatives | Allocate 100 trucks across 20 routes using distance, time, cost, and capacity |
| Knowledge-driven | Apply explicit domain rules | Expert recommendation based on conditions |
| Document-driven | Retrieve and interpret unstructured documents | Search → extract → analyze → recommend |
| Communication-driven | Support collaboration | Group ratings, voting, discussion, and consensus |

These are dominant orientations, not mutually exclusive product categories (slides 22–27). **BI** means business intelligence; **OLAP** means online analytical processing, including multidimensional aggregation and drill-down.

The historical timeline (slide 28) moves from 1960s–70s management information systems (**MIS**), through 1970s–80s DSS, 1980s–90s expert systems, 1990s–2000s warehouses/OLAP, 2000s–10s BI, 2010s–20s big data/ML, to 2020s cognitive and generative systems. These periods overlap; newer techniques do not replace every older one.

The classic diagram is database → model → report → human (slide 29). **Correction:** classical DSS can generate recommendations through optimization and rules; recommendation generation is not exclusive to generative AI. Modern systems may combine big data, ML, knowledge graphs, natural-language processing (**NLP**), computer vision (**CV**), large language models (**LLMs**), agents, and optimization (slide 30).

## 8. Four levels of analytics

- **Descriptive:** what happened?
- **Diagnostic:** why did it happen?
- **Predictive:** what may happen next?
- **Prescriptive:** what action should be considered?

The progression adds assumptions; prediction alone does not establish which intervention is best (slide 31). In the traffic example (slide 32), cameras, GPS, sensors, weather, and history support an illustrative 87% congestion prediction 30 minutes ahead. Signal changes and rerouting are possible recommendations. A person can accept, modify, or reject them. The deck supplies no fitted model or validation evidence for that percentage.

## 9. Supplier decision example and its reproducibility limit

Slides 33–40 describe a supplier comparison. The supplied numeric matrix is:

| Supplier | Price (cost) | Quality (benefit) | Delivery time (cost) | Reliability (benefit) |
|---|---:|---:|---:|---:|
| A | 100 | 8 | 5 | 9 |
| B | 90 | 7 | 4 | 8 |
| C | 110 | 9 | 6 | 9 |
| D | 95 | 8 | 3 | 7 |

**Source limitation:** five criteria are discussed, including service, but the displayed matrix contains only four. The deck does not provide a complete weight vector, service values, or a reproducible normalization procedure. Printed scores B=0.82, A=0.77, C=0.74, D=0.69 must therefore be treated as **illustrative**, not independently calculated from the shown matrix.

The narrative favors B for price/delivery and C for quality. Later, increasing quality importance to 0.40 and setting price to 0.15 produces printed C=0.84 and B=0.78, but the remaining weights and computation are missing. This illustrates preference sensitivity, not a fully specified numerical experiment.

An LLM can explain a verified numerical result in accessible language; the numerical engine should compute the result. An explanation must not manufacture absent inputs or make an invented score appear calculated.

### Supplementary mathematical bridge to Assignment 4

Let $x_{ij}$ be alternative $i$'s value on criterion $j$, with $m$ alternatives and $n$ criteria. Weights satisfy $w_j\ge0$, $\sum_jw_j=1$.

For nonconstant criteria, benefit-oriented min–max utilities are

$$
u_{ij}=\frac{x_{ij}-\min_i x_{ij}}{\max_i x_{ij}-\min_i x_{ij}}\quad\text{(benefit)},\qquad
u_{ij}=\frac{\max_i x_{ij}-x_{ij}}{\max_i x_{ij}-\min_i x_{ij}}\quad\text{(cost)}.
$$

The **weighted sum model (WSM)** gives $S_i=\sum_jw_ju_{ij}$, with larger scores preferred. For example, utilities (0.8, 0.5) and weights (0.6, 0.4) give $0.6(0.8)+0.4(0.5)=0.68$. These numbers are a supplementary illustration, not the supplier solution.

**TOPSIS** means Technique for Order Preference by Similarity to Ideal Solution. Vector-normalize each column, $r_{ij}=x_{ij}/\sqrt{\sum_i x_{ij}^2}$, and weight it, $v_{ij}=w_jr_{ij}$. The positive ideal takes the maximum weighted benefit and minimum weighted cost; the negative ideal takes the opposite. Compute Euclidean distances $D_i^+$ and $D_i^-$ to those ideals and closeness $C_i=D_i^-/(D_i^++D_i^-)$. Larger closeness is preferred.

WSM aggregates utilities; TOPSIS compares distances in weighted criterion space. Different normalization and geometry can yield different rankings. Constant columns, zero norms, zero total distance, ties, and invalid weights need explicit policies; the Assignment 4 plan specifies them. Neither method proves real-world effectiveness of illustrative ratings.

### Supplementary executable arithmetic

```python
probabilities = [0.4, 0.4, 0.2]
profits_million = [30, 10, -15]
assert abs(sum(probabilities) - 1.0) < 1e-12
expected_profit = sum(p * x for p, x in zip(probabilities, profits_million))
utilities, weights = [0.8, 0.5], [0.6, 0.4]
wsm_score = sum(u * w for u, w in zip(utilities, weights))
print(expected_profit, round(wsm_score, 2))  # 13.0 0.68
```

Inputs are assumed scenario probabilities/payoffs and already normalized utilities. The intermediate operations are multiplication and summation. This uses only Python's standard library. It is not a trained model or a supplier-ranking implementation. The source decks supply no executable code. **Verification:** the supplementary snippet was executed and printed `13.0 0.68`.

## 10. DSS, agents, and failure modes

A conventional DSS is typically invoked by a person and supports that person's decision. An **agent** can observe a changing environment, plan, and execute actions within its delegated authority. A system can combine both patterns (slide 41). Autonomous execution is a design choice, not proof of intelligence or safety.

Slides 42–47 distinguish:

- **Bad data:** stale income can corrupt a credit decision.
- **Wrong model:** ignoring seasonality creates systematic forecasting error.
- **Bias:** historical hiring decisions can encode unfair patterns.
- **Hallucination:** a generated explanation can invent a regulatory requirement.

Verification must therefore address data quality, model suitability, distribution changes, fairness, and source-grounded explanations separately.

### Historical cases as reported by the deck

The following preserves lecture content; these historical claims were **not independently researched in this study-note task** and should be verified against original sources before reuse as cited academic evidence (slides 48–56).

| Case | What the deck reports | Decision-support lesson |
|---|---|---|
| IBM Watson for Oncology | Recommendations affected by synthetic or unrepresentative expert cases; unsafe recommendations and project difficulties | Expert input and a famous brand do not substitute for representative validation |
| Google Flu Trends | Search behavior/media effects caused drift; estimates exceeded observed levels by more than twofold in 2012–13; project discontinued | A proxy can change its relationship to the phenomenon being predicted |
| Amazon recruiting | Historical male-dominated hiring data produced penalties for female-associated terms; system discontinued | Historical labels may reproduce discrimination |
| COMPAS | ProPublica analysis reported approximately 45% versus 23% false-positive rates for Black versus White non-reoffenders over two years | Specify cohorts, outcomes, thresholds, and fairness metrics before interpreting a disparity |
| Zillow Offers | 2021 home-business pretax loss around \$422 million and approximately 25% workforce reduction | Forecast error plus operational exposure can turn model mistakes into major losses |
| Knight Capital | Faulty deployment in 2012 led to losses exceeding \$460 million in about 45 minutes | Deployment controls and operational safeguards matter; this is not necessarily an ML failure |

The flu chart visually contrasts prediction and observed behavior. It illustrates divergence; unlabeled or incomplete chart details do not support extracting extra precise measurements.

## 11. University expansion case: answers

Slides 58–59 give application counts: AI 620, Data Science 470, Cybersecurity 590, Software Engineering 840, alongside budget, staff, laboratory, and labor-market considerations.

1. **What is the goal?** Choose a sustainable program expansion that serves students and labor-market needs within university resources. Define the planning horizon and whether educational quality, finances, access, or reputation take priority.
2. **Who decides?** The authorized university leadership or academic governing group, informed by departments, finance, admissions, and employers. Analysts provide evidence rather than assuming authority.
3. **What are the alternatives?** Expand or launch each candidate program; potentially phased expansion, a joint program, or postponement if allowed. Specify scale so alternatives are comparable.
4. **What criteria matter?** Student demand, graduate demand, educational quality/readiness, staffing availability, laboratory investment, recurring cost, expected revenue, and strategic fit. Label directions and units.
5. **What constraints apply?** Budget, qualified staff, laboratory capacity, accreditation, timetable, and minimum educational standards. Remove infeasible options before ranking.
6. **What data are needed?** Applications versus enrollments, conversion rates, capacity, staff workloads/qualifications, salary and vacancy evidence, competing programs, capital/operating costs, and outcome forecasts with uncertainty.
7. **Why are application counts insufficient?** Counts omit cost, feasibility, enrollment conversion, outcomes, and long-term demand. Software Engineering's 840 applications do not by themselves prove it is the best choice.
8. **How can a DSS help?** Integrate evidence, validate it, construct a matrix, expose weights and assumptions, compare feasible options, show sensitivity/scenarios, explain recommendations, and retain leadership's final decision.

The final process diagram (slide 57) links problem, objective, alternatives, criteria, and constraints to data/models/knowledge, then recommendations, the decision maker, a decision, and consequences. Feedback should return consequences to the next decision cycle.

## Revision summary and connections

A defensible decision requires a clear objective, feasible alternatives, meaningful criteria, explicit preferences, and accountable choice. Distinguish uncertainty from structuredness, constraints from weighted criteria, and calculated results from illustrative scores. DSS types describe dominant resources and can be combined. The interface should make evidence and assumptions inspectable.

Lecture 1's cognitive-system framing becomes a concrete decision-support workflow. Lecture 2 explains perception, attention, and memory that prepare evidence. Lecture 3 supplies knowledge graphs, ontologies, and rules. Lecture 4 supplies reasoning and explanation. Lecture 5 connects learning and representation to model quality and its limitations. Lecture 6 integrates those components with decision theory; Assignment 4 will add reproducible multicriteria calculations to Ward's existing action-selection concept.
