# Lecture 7 — Classical multicriteria DSS: WSM, TOPSIS, WPM, AHP and sensitivity analysis

## Sources and reading map

One presentation was supplied: `Lecture  7_1_WSM_TOPSIS.pptx` (52 slides, Russian). One worked example, choosing among four suppliers, runs through the whole deck.

| Slides | Coverage |
|---:|---|
| 1–3 | The classical DSS pipeline, definitions of WSM and TOPSIS, input matrix and criterion types |
| 4–7 | WSM: ratio normalization, weighted sum, ranking |
| 8–16 | TOPSIS: vector normalization, weighting, ideal points, distances, closeness, DSS output |
| 17–24 | Extensions overview; WPM and its comparison with WSM |
| 25–36 | AHP: hierarchy, Saaty scale, comparison matrix, weights, consistency, AHP combined with WSM |
| 37–41 | Sensitivity analysis: varying one weight, the leader-change threshold, other assumptions to vary |
| 42–45 | Rules for forming alternatives and criteria; constraints versus criteria; dominance |
| 46–47 | Ways of assigning weights; swing weighting; group judgments |
| 48–51 | Seven limits on interpreting results; conclusion |
| 52 | Blank |

All 52 slides were read in order from extracted text, tables and rendered slides. Most formulas exist only as images. Every numerical result in the deck was recomputed in Python and matches the slides to the shown rounding. No notebook or self-check document was supplied for this lecture. Sections 9 and 10 are supplementary connections to Assignments 4 and 5 and are marked as such.

## 1. The classical DSS pipeline

The lecture frames a classical multicriteria DSS as **Normalization → WSM / TOPSIS → Ranking** (slides 1–2, 16). Its input has three parts (slide 3):

- the value of each alternative on each criterion;
- the weight of each criterion;
- the type of each criterion: **benefit** (to be maximized) or **cost** (to be minimized).

The running example compares four suppliers with equal weights:

| Supplier | Price ↓ | Quality ↑ | Delivery time ↓ | Reliability ↑ |
|---|---:|---:|---:|---:|
| A | 100 | 8 | 5 | 9 |
| B | 90 | 7 | 4 | 8 |
| C | 110 | 9 | 6 | 9 |
| D | 95 | 8 | 3 | 7 |
| Weight | 0.25 | 0.25 | 0.25 | 0.25 |

Price is in conventional money units, delivery time in days, and quality and reliability in points on one shared scale. Price and time are costs; quality and reliability are benefits.

**WSM** (Weighted Sum Model) multiplies criterion scores by their weights and adds them; the largest sum wins. **TOPSIS** (Technique for Order Preference by Similarity to Ideal Solution) prefers the alternative closest to an ideal solution and farthest from the worst one (slide 2).

## 2. WSM — the weighted sum model

### 2.1 Normalization used in the lecture

Normalization brings all criteria to a comparable scale on which **larger is better** (slide 4). The lecture uses **ratio (linear-max) normalization**:

$$
r_{ij}=\frac{x_{ij}}{\max_i x_{ij}}\quad\text{(benefit)},\qquad
r_{ij}=\frac{\min_i x_{ij}}{x_{ij}}\quad\text{(cost)}.
$$

The best value on each criterion gets 1; every other value gets its proportion of the best. This is **not** the min–max formula used in Assignment 4: here the worst value does not become 0 (section 9).

Worked example for supplier A (slide 5), where the minimum price is 90, minimum time 3, maximum quality 9 and maximum reliability 9:

$$
r_{\text{price}}=\frac{90}{100}=0.9000,\quad
r_{\text{quality}}=\frac{8}{9}=0.8889,\quad
r_{\text{time}}=\frac{3}{5}=0.6000,\quad
r_{\text{reliability}}=\frac{9}{9}=1.
$$

| Supplier | Price | Quality | Time | Reliability |
|---|---:|---:|---:|---:|
| A | 0.9000 | 0.8889 | 0.6000 | 1.0000 |
| B | 1.0000 | 0.7778 | 0.7500 | 0.8889 |
| C | 0.8182 | 1.0000 | 0.5000 | 1.0000 |
| D | 0.9474 | 0.8889 | 1.0000 | 0.7778 |

### 2.2 Weighted sum and ranking

$$
S_i=\sum_j w_j r_{ij}.
$$

With equal weights (slide 6), each score is a quarter of the row sum:

$$
S_A=0.25(0.9000+0.8889+0.6000+1)=0.8472,\qquad
S_D=0.25(0.9474+0.8889+1+0.7778)=0.9035.
$$

| Place | Supplier | WSM score |
|---:|---|---:|
| 1 | D | 0.9035 |
| 2 | B | 0.8542 |
| 3 | A | 0.8472 |
| 4 | C | 0.8295 |

WSM is **compensatory**: a weak value can be offset by strong values elsewhere. D wins despite the lowest reliability because it has the shortest delivery time and a low price.

## 3. TOPSIS — closeness to the ideal solution

The idea is to choose the alternative nearest the best combination of characteristics and farthest from the worst (slide 8). TOPSIS uses its own normalization; it does not reuse the WSM matrix.

**Step 1 — vector normalization.**

$$
r_{ij}=\frac{x_{ij}}{\sqrt{\sum_i x_{ij}^2}}.
$$

| Criterion | Calculation | Denominator |
|---|---|---:|
| Price | $\sqrt{100^2+90^2+110^2+95^2}$ | 198.0530 |
| Quality | $\sqrt{8^2+7^2+9^2+8^2}$ | 16.0624 |
| Time | $\sqrt{5^2+4^2+6^2+3^2}$ | 9.2736 |
| Reliability | $\sqrt{9^2+8^2+9^2+7^2}$ | 16.5831 |

For example $r_{A,\text{price}}=100/198.0530\approx0.5049$. Criterion directions are **kept** at this step: price and time remain "smaller is better" (slide 10).

| Supplier | Price | Quality | Time | Reliability |
|---|---:|---:|---:|---:|
| A | 0.5049 | 0.4981 | 0.5392 | 0.5427 |
| B | 0.4544 | 0.4358 | 0.4313 | 0.4824 |
| C | 0.5554 | 0.5603 | 0.6470 | 0.5427 |
| D | 0.4797 | 0.4981 | 0.3235 | 0.4221 |

**Step 2 — weighting:** $v_{ij}=w_jr_{ij}$. Every value is multiplied by 0.25 (slide 11).

| Supplier | Price | Quality | Time | Reliability |
|---|---:|---:|---:|---:|
| A | 0.12623 | 0.12451 | 0.13479 | 0.13568 |
| B | 0.11361 | 0.10895 | 0.10783 | 0.12060 |
| C | 0.13885 | 0.14008 | 0.16175 | 0.13568 |
| D | 0.11992 | 0.12451 | 0.08087 | 0.10553 |

**Step 3 — ideal and worst points.** The ideal $A^+$ takes the minimum price and time and the maximum quality and reliability; the worst $A^-$ takes the opposite (slide 12):

| Point | Price | Quality | Time | Reliability |
|---|---:|---:|---:|---:|
| Ideal $A^+$ | 0.11361 | 0.14008 | 0.08087 | 0.13568 |
| Worst $A^-$ | 0.13885 | 0.10895 | 0.16175 | 0.10553 |

These are hypothetical combinations: a real supplier with all the ideal values may not exist.

**Step 4 — Euclidean distances** (slide 13):

$$
d_i^+=\sqrt{\sum_j (v_{ij}-A_j^+)^2},\qquad d_i^-=\sqrt{\sum_j (v_{ij}-A_j^-)^2}.
$$

For A:
$$
d_A^+=\sqrt{(0.12623-0.11361)^2+(0.12451-0.14008)^2+(0.13479-0.08087)^2+(0.13568-0.13568)^2}\approx0.05752.
$$

**Step 5 — closeness and ranking** (slides 14–15):

$$
C_i=\frac{d_i^-}{d_i^++d_i^-},\qquad\text{e.g. } C_D=\frac{0.08451}{0.03451+0.08451}\approx0.7100.
$$

| Supplier | $d^+$ (smaller better) | $d^-$ (larger better) | $C$ | Place |
|---|---:|---:|---:|---:|
| A | 0.05752 | 0.04514 | 0.4397 | 3 |
| B | 0.04385 | 0.06141 | 0.5834 | 2 |
| C | 0.08472 | 0.04334 | 0.3384 | 4 |
| D | 0.03451 | 0.08451 | 0.7100 | 1 |

The closer $C$ is to 1, the better. Both methods give **D → B → A → C** here. The DSS output (slide 16) is the recommendation "supplier D" with its supporting scores, TOPSIS 0.7100 and WSM 0.9035.

## 4. WPM — the weighted product model

WPM multiplies criterion values, each raised to the power of its weight (slide 18):

$$
P_i=\prod_{j=1}^{m} r_{ij}^{\,w_j},\qquad r_{ij}>0,\quad \sum_j w_j=1.
$$

Good values raise the product and a weak value lowers it; with positive weights a zero score makes the whole product zero. The lecture applies WPM to the same ratio-normalized matrix as WSM (slide 19). With equal weights, $P_i$ is the geometric mean of the four scores (slide 20):

$$
P_A=0.9^{0.25}\cdot\left(\tfrac{8}{9}\right)^{0.25}\cdot0.6^{0.25}\cdot1^{0.25}=\sqrt[4]{0.48}\approx0.8324,
$$
$$
P_B=\sqrt[4]{1\cdot\tfrac79\cdot\tfrac34\cdot\tfrac89}\approx0.8486,\quad
P_C=\sqrt[4]{\tfrac{9}{11}\cdot1\cdot\tfrac12\cdot1}\approx0.7998,\quad
P_D=\sqrt[4]{\tfrac{18}{19}\cdot\tfrac89\cdot1\cdot\tfrac79}\approx0.8996.
$$

The ranking is again D (0.8996), B (0.8486), A (0.8324), C (0.7998) (slide 22).

| Property | WSM | WPM |
|---|---|---|
| Main operation | Weighted sum | Weighted product |
| Formula | $\sum_j w_jr_{ij}$ | $\prod_j r_{ij}^{w_j}$ |
| Aggregation | Arithmetic | Geometric |
| Weak scores | Can be compensated by strong ones | Lower the result more strongly (scores in 0–1) |
| Requirements | Depend on the chosen scale | Positive values in the standard calculation |

Example (slide 24): scores 1 and 0.1 with weights 0.5 each give $WSM=0.5\cdot1+0.5\cdot0.1=0.55$ but $WPM=\sqrt{1\cdot0.1}\approx0.316$. The two numbers show different degrees of compensation and are not on one utility scale. **Practical limit:** WPM assumes ratios of scores are meaningful. "Quality 8 versus 4 means twice the quality" must be justified, which conventional expert scales often cannot do.

## 5. AHP — the analytic hierarchy process

AHP, developed by Thomas Saaty, represents a problem as a hierarchy and derives priorities from **pairwise comparisons**, with a check of how consistent the judgments are (slide 25). It helps when assigning four weights directly is hard but answering "Is quality or price more important, and by how much?" is easy.

**Hierarchy** (slide 26): goal (choose a supplier) → criteria (price, quality, time, reliability) → alternatives (A–D). Full AHP compares criteria against the goal and then alternatives against each criterion; the lecture first derives only the criterion weights.

**Saaty scale** (slide 27):

| Value | Meaning |
|---:|---|
| 1 | Equal importance |
| 3 | Moderate superiority |
| 5 | Strong superiority |
| 7 | Very strong superiority |
| 9 | Extreme superiority |
| 2, 4, 6, 8 | Intermediate judgments |

**Comparison matrix** (slides 28–30). The matrix is reciprocal: if quality beats price with 3, then $a_{\text{quality,price}}=3$ and $a_{\text{price,quality}}=1/3$. The diagonal is always 1. For $n$ criteria the expert gives only $n(n-1)/2$ independent judgments; for 4 criteria that is 6. The expert's judgments: quality beats price and time with 3, quality beats reliability with 2, reliability beats price and time with 2, and price and time are equally important.

| Row vs column | Price | Quality | Time | Reliability |
|---|---:|---:|---:|---:|
| Price | 1 | 1/3 | 1 | 1/2 |
| Quality | 3 | 1 | 3 | 2 |
| Time | 1 | 1/3 | 1 | 1/2 |
| Reliability | 2 | 1/2 | 2 | 1 |

**Weights** (slides 30–31). The classical method is the principal eigenvector. For hand calculation the lecture uses the **geometric mean of each row**, then normalizes:

$$
g_i=\sqrt[n]{\prod_{j=1}^{n}a_{ij}},\qquad w_i=\frac{g_i}{\sum_k g_k},\qquad
g_{\text{price}}=\sqrt[4]{1\cdot\tfrac13\cdot1\cdot\tfrac12}=\sqrt[4]{\tfrac16}\approx0.6389.
$$

| Criterion | Geometric mean | Weight |
|---|---:|---:|
| Price | 0.6389 | 0.1411 (14.11%) |
| Quality | 2.0598 | 0.4550 (45.50%) |
| Time | 0.6389 | 0.1411 (14.11%) |
| Reliability | 1.1892 | 0.2627 (26.27%) |
| Sum | 4.5269 | 1.0000 |

Quality matters most, then reliability. **Supplementary check:** the exact principal eigenvector of this matrix gives 0.1409, 0.4554, 0.1409 and 0.2628, so the geometric-mean approximation is very close here.

**Consistency** (slides 32–34) is the logical compatibility of the judgments. If quality beats price with 3 and price beats time with 2, a perfectly consistent matrix would have quality beating time with $3\cdot2=6$. That example is hypothetical; in the actual matrix price and time are equal. Real judgments are rarely perfectly consistent, so AHP computes

$$
CI=\frac{\lambda_{\max}-n}{n-1},\qquad CR=\frac{CI}{RI},
$$

where $RI$ is the random index for a matrix of that size. A common acceptance rule is $CR\le0.10$. To estimate $\lambda_{\max}$: multiply the matrix by the weight vector, divide each component of $Mw$ by the matching $w_i$, and average the ratios:

$$
\frac{(Mw)_i}{w_i}\approx(4.0052;\,4.0159;\,4.0052;\,4.0152),\quad
\lambda_{\max}\approx4.0104,\quad CI\approx\frac{4.0104-4}{3}\approx0.00345.
$$

With $RI=0.90$ for $n=4$, $CR\approx0.00345/0.90\approx0.00384=0.384\%$: acceptable, far below 10%. A high CR means contradictory comparisons should be revisited. A low CR shows only internal consistency, **not** that the preferences are objectively right. Supplementary reference values of Saaty's random index (not in the deck): 0.58 for $n=3$, 0.90 for 4, 1.12 for 5, 1.24 for 6, 1.32 for 7.

**From weights to a choice** (slides 35–36). Two approaches:

- **Full AHP:** compare suppliers pairwise on each criterion to get local priorities $p_{ij}$, then aggregate them as $p_i=\sum_j w_jp_{ij}$.
- **AHP + WSM / TOPSIS:** use AHP only for the weights, then apply another method to the original matrix.

With the AHP weights and the WSM ratio normalization, the result is C 0.9038 (1st), D 0.8836, A 0.8789, B 0.8344. **The winner changes from D to C** because quality now carries about 45.5% of the weight. This is AHP + WSM, not full AHP.

## 6. Sensitivity analysis

Sensitivity analysis shows how strongly a result depends on the weights and other assumptions (slide 37). The question asked is whether the leader survives if reliability becomes more important than price and speed.

**Varying one weight.** Let reliability have weight $t$ and split the rest equally:

$$
w_{\text{reliability}}=t,\qquad w_{\text{price}}=w_{\text{quality}}=w_{\text{time}}=\frac{1-t}{3},
$$

so the weights always sum to 1. Using the same normalized matrix (slide 38):

| Reliability weight | Each other weight | A | B | C | D | Leader |
|---:|---:|---:|---:|---:|---:|---|
| 25% | 25% | 0.8472 | 0.8542 | 0.8295 | 0.9035 | D |
| 40% | 20% | 0.8778 | 0.8611 | 0.8636 | 0.8784 | D |
| 55% | 15% | 0.9083 | 0.8681 | 0.8977 | 0.8532 | A |
| 70% | 10% | 0.9389 | 0.8750 | 0.9318 | 0.8281 | A |

A takes over because its reliability is 9 and D's is 7.

**Threshold where the leader changes** (slides 39–40). Each score is linear in $t$:

$$
S_A(t)=\frac{1-t}{3}\left(0.9+\tfrac89+0.6\right)+t\approx0.796296+0.203704\,t,
$$
$$
S_D(t)=\frac{1-t}{3}\left(\tfrac{18}{19}+\tfrac89+1\right)+\tfrac79\,t\approx0.945419-0.167641\,t.
$$

Setting $S_A(t)=S_D(t)$ gives

$$
t=\frac{0.945419-0.796296}{0.203704+0.167641}\approx0.4016.
$$

Below about **40.16%** D leads; at the threshold A and D are equal; above it A leads while $t<1$. At $t=1$ only reliability counts, so A and C share first place. The threshold holds only for WSM, this normalization and this rule for redistributing the weights.

**What else can be varied** (slide 41): weights (raise quality's importance), input values (D's delivery time rising from 3 to 5 days), expert judgments (another expert group compares criteria differently), the normalization method, and the aggregation method (compare WSM, WPM and TOPSIS). A **robust** decision holds across a reasonable range of assumptions. If a small change in weights changes the leader, present several close options and explain the conditions under which each is preferred.

## 7. Forming alternatives, criteria and weights

### 7.1 Alternatives

An **alternative** is a concrete, feasible course of action (slide 42). Comparing suppliers fairly requires:

| Rule | Example |
|---|---|
| One task | All supply the required product |
| Comparable volume | Price is for the same batch size |
| Same conditions | Delivery, taxes and packaging included |
| Real availability | The supplier can sign a contract |
| One evaluation horizon | Terms valid on the same date |

**Constraints first, then the ranking.** With a maximum budget of 100, supplier C (price 110) leaves the feasible set; its high quality does not compensate for breaking a hard budget. With mandatory reliability of at least 8, D fails (slide 43). Distinguish a **constraint** ("delivery within 5 days") from a **criterion** ("among feasible suppliers, prefer shorter delivery").

**Dominance:** if one alternative is no worse on every criterion and strictly better on at least one, the other has no advantage within the model. No such pairs exist in the example table; this was rechecked.

### 7.2 Criteria

Criteria must reflect the goal and have a clear way of being measured (slide 44):

| Requirement | How to apply it |
|---|---|
| Link to the goal | Evaluate properties that affect the choice |
| Clear definition | Express "reliability" through a concrete indicator |
| Measurability | Give a unit or scale |
| One direction | State benefit or cost |
| No duplication | Do not count one effect several times |
| Sufficient completeness | Do not omit essential characteristics |

**Operationalization** (slide 45): reliability becomes "share of orders delivered complete and on time in the last 12 months, %"; quality becomes "share of products accepted without remarks, %". If points are used, define what 7, 8 and 9 mean. **Avoid double counting:** if reliability already includes on-time delivery, a separate delivery-time criterion partly counts the same factor. Separate them, for example time = promised delivery duration, reliability = probability of meeting obligations.

### 7.3 Weights

A weight is a criterion's relative influence **in a specific model**; it cannot be interpreted apart from the score scale and the normalization (slide 46).

| Method | How the weight is set | Feature |
|---|---|---|
| Equal weights | $w_j=1/m$ | Transparent starting hypothesis |
| Direct assignment | The decision maker distributes 100 points | Fast but needs justification |
| Ranking | Criteria are ordered, ranks converted to weights | Convenient but captures differences weakly |
| AHP | Pairwise comparisons | Includes a consistency check |
| Swing weighting | Value of moving from the worst to the best level | Explicitly accounts for each criterion's range |
| Weights from data | E.g. from spread or information content | Reflect the data, not necessarily the decision maker's preferences |

Direct assignment example (slide 47): price 30, quality 35, time 15, reliability 20 points, giving weights 0.30, 0.35, 0.15 and 0.20. **Why swing weighting helps:** "Is price or quality more important?" is too abstract. "Is lowering the price from 110 to 90 worth more than raising quality from 7 to 9?" values a concrete improvement. For group decisions, agree in advance how opinions are combined; in group AHP, pairwise judgments can be aggregated with the geometric mean.

## 8. Seven limits on interpreting results

1. **First place is best only under the model's conditions.** Correct wording: "With equal weights, the chosen normalization and these input values, supplier D ranks first" (slide 48).
2. **A score is not a probability of success.** TOPSIS 0.71 does not mean a 71% chance of successful delivery; it is relative closeness to the ideal.
3. **Numbers from different methods are not directly comparable** (slide 49): WSM gives a weighted sum, WPM a weighted product, TOPSIS relative closeness to the ideal, AHP a priority in a hierarchy.
4. **A small gap is not always a real advantage.** At a reliability weight of 40%, $S_D=0.87836$ and $S_A=0.87778$, a difference of about 0.00058, too small for a confident choice when expert scores are imprecise.
5. **A high total can hide an unacceptable value** (slide 50). An alternative below a mandatory level must be excluded before aggregation.
6. **The ranking depends on data quality and model design.** Measurement errors, subjective scores, duplicated criteria and unjustified weights can change the outcome.
7. **Changing the set of alternatives can change the ranking.** When normalization uses current minima and maxima, or the ideal points change, adding an alternative can reorder the others. Recompute after the set changes.

**Conclusion** (slide 51): with equal weights WSM, WPM and TOPSIS all choose D. With AHP weights favouring quality, WSM chooses C. Raising the reliability weight with the rest split equally moves the WSM leader from D to A at about 40.16%. A recommendation must therefore come with an explanation of the preferences and a robustness check.

## 9. Supplementary bridge to Assignment 4 (Ward Decision Lab)

Assignment 4 used **min–max** normalization for WSM, $u=(x-\min)/(\max-\min)$ for benefits and $(\max-x)/(\max-\min)$ for costs. The lecture uses **ratio** normalization, $x/\max$ and $\min/x$. Both are linear, but they encode different assumptions:

| | Min–max (Assignment 4) | Ratio (Lecture 7) |
|---|---|---|
| Best value | 1 | 1 |
| Worst value | 0 | Its proportion of the best (above 0) |
| What it compares | Position within the observed range | Proportion relative to the best value |
| Needs | A non-constant column | Ratio-meaningful values; costs must be above 0 |

Applying the lecture's normalization to the Assignment 4 matrix (recomputed) gives baseline WSM scores of A5 0.822, A2 0.752, A4 0.731, A3 0.678 and A1 0.668. **The WSM winner changes from A2 (alternative meal) to A5 (water)** and then agrees with TOPSIS. With time-focused weights A5 still wins (0.931). This is exactly slide 41's "check the normalization method": the choice of normalization alone can change a recommendation.

Min–max remains defensible for Assignment 4. Its cost criteria allow 0 (0–120 minutes, 0–10 effort points), where $\min/x$ is undefined or degenerate. Its ratings are conventional points without a meaningful zero, which slide 24 warns about for ratio-based methods. The correct way to state the Assignment 4 result is "under min–max normalization and the baseline weights, WSM ranks A2 first".

## 10. Supplementary connection to Assignment 5

Assignment 5 (football analytics) asks for cognitive technologies and DSS used partly or fully. Lecture 7 supplies the decision layer for its transfer and investment scenarios:

- **Constraints before ranking:** budget, wage ceiling, age range, position and minimum playing time remove infeasible players first (slides 42–43, 50).
- **Dominance filter:** drop players who are no better than another candidate on any criterion and worse on at least one (slide 43).
- **Criteria rules:** position-specific, operationalized and non-duplicated indicators, such as per-90 statistics rather than raw totals (slides 44–45).
- **Weights:** the coach's or sporting director's priorities through AHP with a consistency check, or swing weighting (slides 25–34, 46–47).
- **Ranking:** WSM or TOPSIS, with WPM where a single very weak attribute should not be compensated (slides 4–24).
- **Sensitivity:** the leader-change threshold answers defence questions such as "what changes if the budget is cut by 20%?" (slides 37–41).
- **Honest interpretation:** a score is not a probability that a transfer succeeds (slide 48).

## Supplementary executable arithmetic

```python
import numpy as np

X = np.array([[100, 8, 5, 9], [90, 7, 4, 8], [110, 9, 6, 9], [95, 8, 3, 7]], float)
benefit = np.array([False, True, False, True])          # price, quality, delivery time, reliability
w = np.full(4, 0.25)

R = np.where(benefit, X / X.max(axis=0), X.min(axis=0) / X)   # WSM/WPM normalisation (slides 4, 19)
wsm = R @ w
wpm = np.prod(R ** w, axis=1)

V = w * X / np.sqrt((X ** 2).sum(axis=0))                      # TOPSIS (slides 8-14)
best = np.where(benefit, V.max(axis=0), V.min(axis=0))
worst = np.where(benefit, V.min(axis=0), V.max(axis=0))
d_plus = np.sqrt(((V - best) ** 2).sum(axis=1))
d_minus = np.sqrt(((V - worst) ** 2).sum(axis=1))
topsis = d_minus / (d_plus + d_minus)

M = np.array([[1, 1/3, 1, 1/2], [3, 1, 3, 2], [1, 1/3, 1, 1/2], [2, 1/2, 2, 1]])
g = M.prod(axis=1) ** (1 / 4)
w_ahp = g / g.sum()                                            # slides 30-31
lam = ((M @ w_ahp) / w_ahp).mean()
cr = (lam - 4) / 3 / 0.90                                      # slides 33-34

print(wsm.round(4), wpm.round(4), topsis.round(4))
print(w_ahp.round(4), round(cr, 5))
```

Order of suppliers in every array: A, B, C, D. The deck supplies no executable code; this snippet only reproduces its worked example. **Verification:** the snippet was executed with NumPy and printed `[0.8472 0.8542 0.8295 0.9035] [0.8324 0.8486 0.7998 0.8996] [0.4397 0.5834 0.3384 0.71  ]` and `[0.1411 0.455  0.1411 0.2627] 0.00384`, matching slides 7, 15, 22, 31 and 34.

## Revision summary and connections

A classical multicriteria DSS normalizes a decision matrix, aggregates it and ranks the alternatives. WSM adds weighted normalized scores and is fully compensatory. WPM multiplies scores raised to their weights and punishes weak values more. TOPSIS measures distance to an ideal and a worst point. AHP turns pairwise judgments into weights and checks their consistency. Sensitivity analysis tests whether the leader survives other plausible weights and finds the threshold where it changes. Results are meaningful only under the stated normalization, weights, data and constraints. Constraints come before scoring, criteria must be operationalized without double counting, and a score is never a probability.

Lecture 6 defined decision problems and DSS types. Lecture 7 supplies the calculations of a model-driven DSS. Assignment 4 implemented WSM and TOPSIS in the Ward Decision Lab, and this lecture adds a normalization check, WPM, AHP-derived weights and threshold-style sensitivity analysis. Assignment 5 applies the same decision layer to football transfer or investment decisions built on analytics and machine learning.
