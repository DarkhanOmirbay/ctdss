# Assignment 4 — Ward Defense Guide

This guide explains what the assignment requires, what we implemented, what to demonstrate, and how to answer likely questions.

> **Main message:** Ward supports the user's decision by comparing eligible actions transparently. We implement two multicriteria methods—WSM and TOPSIS—and show how preferences affect their rankings.

## 1. What did the assignment require?

Assignment 4 asks us to build a **Decision Support System (DSS)** that compares alternatives using several criteria.

### Task 4.1 — Describe the decision problem

We needed to define:

- **Decision maker:** who makes the final choice.
- **Objective:** what the decision should achieve.
- At least **five alternatives**.
- At least **five evaluation criteria**.
- Each criterion's **unit** and **direction**:
  - **Benefit:** higher is better.
  - **Cost:** lower is better.
- **Constraints:** conditions that make an option unavailable.
- **Consequences:** possible outcomes and tradeoffs.
- **Problem type:** structured, semi-structured or unstructured.
- **DSS type:** for example, model-driven or knowledge-driven.
- An initial **decision matrix**.
- Criterion **weights totaling 1**.

### Task 4.2 — Implement the system

The Python application had to:

1. Accept alternatives, criteria, values, directions and weights.
2. Validate the inputs.
3. Normalize the matrix.
4. Calculate **WSM** scores and rankings.
5. Calculate **TOPSIS**, including its intermediate steps.
6. Compare the two rankings.
7. Provide at least **two visualizations**.
8. Allow changing weights and recalculating.

We chose **Streamlit** for the interface.

## 2. What decision does our application support?

Our question is:

> Which eligible routine coaching action best fits the current illustrative situation and the user's preferences?

**Decision maker:** the user. Ward recommends; the user decides.

**Objective:** balance contextual relevance, user preferences, supporting information, time and practical effort.

We compare five actions:

| Alternative | Meaning |
|---|---|
| A1 — Post-meal walk | Consider a short walk when feasible |
| A2 — Alternative meal | Consider an available, acceptable meal alternative |
| A3 — Meal order | Consider changing the order of meal components |
| A4 — Starch portion | Consider adjusting the starch component |
| A5 — Water alternative | Consider replacing a sugary drink with water |

**Important statement during the defense:**

> Our matrix contains synthetic teaching values. They demonstrate the decision methods; they are not measured medical benefits or predictions of glucose reduction.

## 3. What criteria and weights did we use?

| Criterion | Unit | Direction | Weight |
|---|---|---|---:|
| Context relevance | 0–10 points | Benefit | 0.30 |
| Preference fit | 0–10 points | Benefit | 0.25 |
| Supporting information | 0–10 points | Benefit | 0.20 |
| Additional time | Minutes | Cost | 0.15 |
| Practical effort | 0–10 points | Cost | 0.10 |
| **Total** | | | **1.00** |

Explain the choices:

> We give the most importance to relevance and user preference. Supporting information also matters, while time and effort represent practical burdens. These are initial assumptions that the user can change.

Two distinctions matter:

- **Supporting information** means information supporting an action's applicability—not proof of medical effectiveness.
- **Effort** means practical complexity, while **time** measures minutes. They should not simply duplicate each other.

### Initial decision matrix

All values below are illustrative, including time estimates.

| Alternative | Relevance ↑ | Preference ↑ | Support ↑ | Time, min ↓ | Effort ↓ |
|---|---:|---:|---:|---:|---:|
| A1 — Walk | 9 | 6 | 7 | 15 | 6 |
| A2 — Alternative meal | 8 | 9 | 8 | 10 | 5 |
| A3 — Meal order | 7 | 7 | 5 | 2 | 2 |
| A4 — Starch portion | 8 | 5 | 6 | 1 | 4 |
| A5 — Water alternative | 6 | 8 | 6 | 1 | 1 |

The fictional baseline includes a starch item, separable meal components and a sugary drink. An acceptable alternative meal and water are available, and walking is feasible. This makes all five alternatives eligible for the baseline demonstration.

## 4. How is this connected to our previous assignments?

| Assignment | Main contribution |
|---|---|
| **1** | Analyze Ward's cognitive functions |
| **2** | Design the architecture and component interactions |
| **3** | Implement perception, attention, memory and knowledge-based reasoning |
| **4** | Make action comparison explicit using two mathematical ranking methods |

In Assignment 3, Ward used a hand-set action score:

```text
Relevance + PreferenceFit − RiskPenalty
```

Assignment 4 introduces an explicit matrix, criterion directions, adjustable weights, normalization, WSM and TOPSIS.

Say:

> We reused Ward's action-selection concept, but implemented Assignment 4 as a standalone application. It does not connect to the previous application's patient memory or neural models.

## 5. Why do we check constraints before ranking?

**A constraint is different from a preference.**

- “I prefer not to walk” can influence a preference score.
- “Walking is impossible” should exclude walking.

Our application checks:

- Whether the upstream status permits routine ranking.
- Whether each action is applicable and available.
- Explicit user prohibitions.
- An optional hard time limit.

A safety alert, confirmation request, insufficient-data status or no-action status blocks routine ranking. These statuses are supplied by the demonstration scenario; the application is not a complete clinical triage system.

> An unsuitable action cannot become acceptable just because it scores highly on other criteria. We exclude it before calculating normalization and rankings.

Excluded actions also do not affect the remaining options' minimums, maximums or TOPSIS ideal points.

## 6. How does WSM work?

**WSM means Weighted Sum Model.**

### Step 1: Normalize the criteria

We cannot directly add minutes and preference points. We first convert values into comparable utilities.

For a **benefit** criterion:

```text
utility = (value − column minimum) / (column maximum − column minimum)
```

For a **cost** criterion:

```text
utility = (column maximum − value) / (column maximum − column minimum)
```

After either transformation, **higher utility is better**.

### Step 2: Multiply by weights

Each normalized value is multiplied by its criterion's weight.

### Step 3: Add the contributions

```text
WSM score = sum(weight × utility) across all criteria
```

The highest total receives first place.

### Worked example: A2

A2 has relevance 8, while the minimum is 6 and maximum is 9:

```text
Relevance utility = (8 − 6) / (9 − 6) = 2/3
Relevance contribution = 0.30 × 2/3 = 0.20
```

Its complete utility vector is:

```text
(relevance, preference, support, time, effort)
= (2/3, 1, 1, 5/14, 1/5)
```

Adding all five contributions:

```text
WSM(A2) = 0.30 × 2/3
        + 0.25 × 1
        + 0.20 × 1
        + 0.15 × 5/14
        + 0.10 × 1/5
        ≈ 0.723571
```

**Simple spoken explanation:**

> WSM converts all criteria into utilities, multiplies them by importance weights and adds the contributions.

## 7. How does TOPSIS work?

**TOPSIS means Technique for Order Preference by Similarity to Ideal Solution.**

Its central idea is:

> A good alternative should be close to the ideal best option and far from the ideal worst option.

### Step 1: Vector-normalize each raw criterion column

```text
column norm = sqrt(sum of squared values in that column)
normalized value = raw value / column norm
```

### Step 2: Apply weights

```text
weighted normalized value = weight × normalized value
```

### Step 3: Construct ideal best and ideal worst

| Criterion type | Ideal best | Ideal worst |
|---|---|---|
| Benefit | Maximum weighted value | Minimum weighted value |
| Cost | Minimum weighted value | Maximum weighted value |

The ideal point may combine the best values from different alternatives. It does not have to be an actual available option.

### Step 4: Calculate distances

```text
D+ = sqrt(sum of squared differences from the ideal best)
D− = sqrt(sum of squared differences from the ideal worst)
```

### Step 5: Calculate closeness and rank

```text
Closeness = D− / (D+ + D−)
```

Higher closeness is preferred.

For A2:

```text
D+ ≈ 0.088110069
D− ≈ 0.093175593
Closeness ≈ 0.513971
```

**Do not say:** “TOPSIS uses the same normalized matrix as WSM.”

Our implementation uses **min–max normalization for WSM** and **vector normalization for TOPSIS**.

## 8. What results did we obtain?

Under the baseline weights:

| Alternative | WSM score | WSM rank | TOPSIS score | TOPSIS rank |
|---|---:|---:|---:|---:|
| A1 — Walk | 0.495833 | 3 | 0.309256 | 5 |
| A2 — Alternative meal | **0.723571** | **1** | 0.513971 | 4 |
| A3 — Meal order | 0.444286 | 5 | 0.654345 | 2 |
| A4 — Starch portion | 0.456667 | 4 | 0.612638 | 3 |
| A5 — Water alternative | 0.504167 | 2 | **0.690744** | **1** |

**WSM selects A2. TOPSIS selects A5.**

### Why are the winners different?

> The methods use different normalization and aggregation procedures. WSM stretches each criterion's observed range to zero–one and adds weighted utilities. TOPSIS compares geometric distances after vector normalization.

For this matrix:

- A2's strong preference and support help it win under WSM.
- A5's low time and effort place it closer to the TOPSIS ideal.

**Different rankings are not automatically a bug.** They reveal how modeling assumptions affect the recommendation.

Neither score is a probability of medical success, and we should not average the two scores.

## 9. What should we show during the demonstration?

Open `http://localhost:8504` on the computer running the application. This address only works when the demo server is running on that computer; it is not a public link for groupmates.

Use this sequence:

| Step | What to show | What to explain |
|---|---|---|
| **1** | Task 4.1 explanation and input matrix | Decision maker, objective, five actions, five criteria and synthetic data |
| **2** | Baseline weights | Directions, units and weight total of 1 |
| **3** | Baseline rankings | WSM chooses A2; TOPSIS chooses A5 |
| **4** | WSM calculation tab | Normalized utilities and weighted contributions |
| **5** | TOPSIS calculation tab | Norms, weighted matrix, ideals, distances and closeness |
| **6** | Bar charts and heatmap | Scores and criterion-level strengths/weaknesses |
| **7** | **Time-focused** preset | Both methods now select A5 |
| **8** | **Relevance-focused** preset | Both methods now select A1 |
| **9** | Disable walking or sugary-drink applicability | The action is excluded before recalculation |
| **10** | Select a safety-alert scenario | Routine ranking is blocked |
| **11** | Enter invalid weights | The application shows an error and removes the current ranking |
| **12** | CSV/JSON downloads | Results and calculation inputs can be inspected and reproduced |

You do not need to read every matrix entry aloud. Explain the purpose of each stage and work through **one alternative**.

### Starting the application

From the `week4/ward_mcdm_demo` folder, with its environment already installed:

```bash
source .venv/bin/activate
python -m streamlit run app.py --server.port 8504
```

For a fresh installation, follow the README included in the demo folder. Before the defense, confirm that the app opens, the baseline results appear and the presets work.

## 10. How did we implement and test it?

We used:

- **Python** for application logic.
- **pandas** for decision matrices.
- **NumPy** for numerical calculations.
- **Streamlit** for interaction.
- **Altair** for charts.
- **pytest and Streamlit AppTest** for testing.

The source is separated by responsibility:

| File | Responsibility |
|---|---|
| `validation.py` | Validate matrix values, metadata and weights |
| `eligibility.py` | Apply gates and hard constraints |
| `model.py` | WSM, TOPSIS, rankings and comparison |
| `data_io.py` | Load fixtures and export results |
| `app.py` | Interface, tables and charts |
| `tests/` | Numerical and behavior checks |

**46 tests passed in the implementation verification run.** These cover baseline calculations, independent intermediate-value checks, changed weights, invalid inputs, ties, constant columns, exclusions, blocked states, exports and interface interactions.

Say:

> The tests verify software behavior and arithmetic. They do not validate the medical effectiveness of the illustrative actions.

## 11. Questions the teacher may ask

### Why is the problem semi-structured?

The calculations are fully specified, but choosing criteria, assigning ratings and setting preferences requires human judgment.

### Why is it a model-driven DSS?

Mathematical models—WSM and TOPSIS—produce the rankings. Eligibility rules provide a supporting knowledge-driven layer.

### Where did the scores come from?

They are explicitly synthetic values designed to demonstrate tradeoffs. They were not learned from patient data.

### Why do the weights total 1?

This expresses relative importance on a normalized scale and makes WSM contributions interpretable.

### Which method is correct?

Both correctly implement their stated models. Their suitability depends on the decision assumptions; disagreement motivates inspection and sensitivity analysis.

### What happens if all alternatives have the same value on a criterion?

That criterion cannot distinguish them. Our WSM policy assigns utility 0.5; TOPSIS gives it zero distance contribution. The criterion's weight remains unchanged.

### What happens if a TOPSIS column norm is zero?

The normalized column is set to zero. If the total distance to both ideals is at most `1e-15`, closeness is set to 0.5 to indicate no numerical separation.

### How do we handle ties?

Scores within `1e-9` of the highest score in their tie group receive competition ranks, such as **1, 1, 3**. Display order does not imply a unique winner. Ranking uses unrounded scores.

### What happens if only one action remains?

It is labeled the only eligible option, with neutral scores of 0.5—not presented as mathematically superior to alternatives that cannot be chosen.

### What happens if no actions remain?

The application displays that no eligible alternatives remain and does not calculate a ranking.

### What happens if weights do not total 1?

A materially incorrect total blocks the ranking. The user can explicitly select “Normalize entered weights” when all values are finite, nonnegative and have a positive total. Negative or all-zero weights are rejected.

### What is sensitivity analysis?

Changing weights or assumptions to see how the result changes. Our time-focused and relevance-focused presets demonstrate this directly.

### What is the main limitation?

The ratings and preferences are illustrative, so the results demonstrate decision-support calculations rather than real-world health effectiveness.

## 12. Short opening and closing statements

### Opening

> For Assignment 4, we developed a standalone decision-support application based on Ward. It compares five routine coaching actions using five criteria. We first check eligibility, then calculate WSM and TOPSIS rankings. Users can inspect every calculation, change weights and see how the decision changes.

### Closing

> Our main contribution is a transparent and reproducible decision process. The application shows how inputs, constraints and preferences lead to different rankings. It supports human judgment rather than replacing it.

## 13. Final preparation checklist for the group

Everyone should be able to explain:

- What decision our application supports and who makes the final choice.
- The five alternatives and five criteria.
- Benefit versus cost criteria.
- Hard constraints versus weighted preferences.
- The basic steps of WSM and TOPSIS.
- Why the baseline winners differ.
- How changing weights changes the recommendation.
- Why the input values are illustrative and the scores are not medical probabilities.
- What was tested and what the tests do not establish.

For the demonstration, assign someone to explain the problem, someone to explain the methods, and someone to operate the application and discuss results. Everyone should still understand the complete workflow.
