# Lecture 8 — Decision making under risk and uncertainty (CampusAI case)

## Sources and reading map

One presentation was supplied: `Lecture_8_1_DSS.pptx` (39 slides, Russian). One worked case, launching the student web service **CampusAI**, runs through the whole deck. All parameters are invented for teaching ("учебная финансовая модель").

| Slides | Coverage |
|---:|---|
| 1–3 | Learning outcomes; certainty, risk and uncertainty |
| 4–9 | The CampusAI case: demand scenarios, three launch strategies, profit formula, payoff matrix |
| 10–12 | Risk: probabilities and the EMV criterion |
| 13–22 | Uncertainty: Wald (maximin), maximax, Savage (minimax regret), Hurwicz, Laplace; comparison of all criteria |
| 23–27 | EVPI: the value of perfect information; abbreviation table |
| 28–34 | Bayes: updating probabilities after an imperfect forecast; EVSI |
| 35–36 | Sensitivity analysis: probabilities and price |
| 37–39 | Checklist before a real decision; summary |

Every number in the deck was recomputed in Python and matches the slides. One slide-level detail differs: at α = 0.5 Hurwicz gives a **tie** between A and B (2.20 each), while slide 19 lists A (section 6).

## 1. Three information situations (slide 3)

| Situation | What is known | Approach |
|---|---|---|
| Certainty | The outcome of each alternative | Maximise the result |
| Risk | Outcomes **and** their probabilities (given or reasonably estimated) | Expected values |
| Uncertainty | Outcomes without reliable probabilities | Choice criteria (attitude to risk) |

The deciding question is "do we have credible probabilities?" Yes → risk, use EMV. No → uncertainty, use Wald, maximax, Savage, Hurwicz or Laplace.

## 2. The CampusAI model

CampusAI is a web service that explains material and creates tests and summaries. Monetisation: an annual subscription of **P = 10 000 ₸**. Planning horizon: the first year after launch.

**Demand scenarios** (number of paying subscribers per year, slide 5):

| Scenario | Subscriptions | Unconstrained revenue |
|---|---:|---:|
| Low | 500 | 5 M ₸ |
| Medium | 1 500 | 15 M ₸ |
| High | 3 000 | 30 M ₸ |

**Strategies** (slide 6). Variable cost is the same for all: **V = 2 000 ₸** per served subscription.

| Strategy | Capacity K | Fixed cost F |
|---|---:|---:|
| A — pilot | 800 | 3 M ₸ |
| B — staged launch | 1 800 | 7 M ₸ |
| C — full launch | 3 500 | 13 M ₸ |

**Profit formula** (slide 7). Capacity limits what can be served:

$$
\Pi=(P-V)\cdot\min(D,K)-F .
$$

Example, strategy B at medium demand: $(10\,000-2\,000)\cdot\min(1500,1800)-7\,000\,000=8000\cdot1500-7\,000\,000=5\,000\,000$ ₸.

**Payoff matrix** $\Pi_{ij}$, M ₸ (slide 8). Rows are strategies, columns are states of nature (demand scenarios):

| Strategy | Low (500) | Medium (1500) | High (3000) |
|---|---:|---:|---:|
| A — pilot | 1.0 | 3.4 | 3.4 |
| B — staged | −3.0 | 5.0 | 7.4 |
| C — full | −9.0 | −1.0 | 11.0 |

Check of one cell, A at high demand: $\min(3000,800)=800$, so $8000\cdot800-3\,000\,000=3.4$ M. The pilot is **capped by capacity**, which is why A earns the same 3.4 at medium and high demand.

No strategy dominates in every state (slide 9): C is best at high demand and worst at low demand, A is the reverse.

## 3. Decision under risk: EMV (slides 10–12)

Assumed probabilities: low 0.25, medium 0.50, high 0.25 (sum = 1).

$$
EMV(A_i)=\sum_j p_j\,\Pi_{ij}.
$$

| Strategy | Substitution | EMV, M ₸ |
|---|---|---:|
| A | 0.25·1 + 0.50·3.4 + 0.25·3.4 | 2.80 |
| B | 0.25·(−3) + 0.50·5 + 0.25·7.4 | **3.60** |
| C | 0.25·(−9) + 0.50·(−1) + 0.25·11 | 0.00 |

Choice: **B**, EMV 3.6 M ₸. EMV maximises the average over *repeatable* situations. It does not guarantee a profit in a single launch: B can still lose 3 M at low demand.

## 4. Decision under uncertainty (slides 13–22)

No probabilities are used. Three attitudes: optimism, caution, regret.

### 4.1 Wald (maximin) — the pessimist

$$
A^*=\arg\max_i\big[\min_j\Pi_{ij}\big].
$$

Row minima: A = 1.0, B = −3.0, C = −9.0. Choice **A**: the best guaranteed level is +1 M.

### 4.2 Maximax — the optimist

$$
A^*=\arg\max_i\big[\max_j\Pi_{ij}\big].
$$

Row maxima: A = 3.4, B = 7.4, C = 11.0. Choice **C**. It ignores possible losses.

### 4.3 Savage (minimax regret) — "what did I miss?"

Regret in a state is the gap to the best strategy **in that state**:

$$
R_{ij}=\max_k\Pi_{kj}-\Pi_{ij},\qquad A^*=\arg\min_i\big[\max_j R_{ij}\big].
$$

Best result per state: low 1.0, medium 5.0, high 11.0.

| Strategy | Low | Medium | High | Max regret |
|---|---:|---:|---:|---:|
| A | 0.0 | 1.6 | 7.6 | 7.6 |
| B | 4.0 | 0.0 | 3.6 | **4.0** |
| C | 10.0 | 6.0 | 0.0 | 10.0 |

Choice **B**: the worst missed opportunity is 4 M. Regrets are never negative, and every column has a zero.

### 4.4 Hurwicz — a compromise

$$
H_i=\alpha\max_j\Pi_{ij}+(1-\alpha)\min_j\Pi_{ij},\qquad 0\le\alpha\le1.
$$

α is the **decision maker's optimism**, not a probability of high demand and not a probability of success. At α = 0.6:

| Strategy | Substitution | H, M ₸ |
|---|---|---:|
| A | 0.6·3.4 + 0.4·1 | 2.44 |
| B | 0.6·7.4 + 0.4·(−3) | **3.24** |
| C | 0.6·11 + 0.4·(−9) | 3.00 |

Special cases: α = 0 is Wald, α = 1 is maximax, α = 0.5 weights best and worst equally.

**Dependence on α** (slide 19, recomputed over a finer grid):

| α | H(A) | H(B) | H(C) | Best |
|---:|---:|---:|---:|---|
| 0.2 | 1.48 | −0.92 | −5.00 | A |
| 0.5 | 2.20 | 2.20 | 1.00 | A = B (tie) |
| 0.6 | 2.44 | 3.24 | 3.00 | B |
| 0.8 | 2.92 | 5.32 | 7.00 | C |
| 1.0 | 3.40 | 7.40 | 11.00 | C |

Switch points: $H_A=1+2.4\alpha$, $H_B=-3+10.4\alpha$, $H_C=-9+20\alpha$. A = B at α = 0.5; B = C at α = 0.625. So A wins for α < 0.5, B for 0.5 < α < 0.625, C for α > 0.625.

### 4.5 Laplace — equal probabilities

$$
L_i=\frac{1}{n}\sum_j\Pi_{ij}.
$$

A = 2.60, B = 3.13, C = 0.33. Choice **B**. This is an *assumption* of equal likelihood, not an estimate from data.

### 4.6 Why the answers differ (slide 22)

| Criterion | Choice | Logic |
|---|---|---|
| EMV (risk) | B | Maximum average profit |
| Wald | A | Protection against the worst case |
| Maximax | C | Bet on the best outcome |
| Savage | B | Limit regret |
| Hurwicz (α = 0.6) | B | Compromise |
| Laplace | B | Equal scenario weights |

There is no single "best" criterion. The criterion encodes the decision maker's attitude to risk and what information is available.

## 5. Value of information (slides 24–27)

**EVPI** — the expected value of perfect information: how much it is worth paying, at most, to learn the scenario *before* deciding.

$$
EVwPI=\sum_j p_j\max_i\Pi_{ij},\qquad EVPI=EVwPI-\max_i EMV(A_i).
$$

With perfect information we pick the best strategy per state: A at low (1), B at medium (5), C at high (11):

$$
EVwPI=0.25\cdot1+0.50\cdot5+0.25\cdot11=5.50,\qquad EVPI=5.50-3.60=1.90\text{ M ₸}.
$$

Buying a perfect forecast is worthwhile only if it costs less than 1.9 M: at 1 M the net gain is +0.9 M; at 2.5 M it is a loss. EVPI is an **upper bound** on the value of any forecast.

| Abbreviation | Meaning |
|---|---|
| EV | Expected value |
| EMV | Expected monetary value |
| EVwPI | Expected value with perfect information |
| EVPI | Expected value of perfect information |
| EVSI | Expected value of sample (imperfect) information |

## 6. Bayes: updating with an imperfect forecast (slides 28–34)

A forecasting system gives a signal "+" (high demand expected). Its reliability: $P(+\mid\text{low})=0.10$, $P(+\mid\text{medium})=0.40$, $P(+\mid\text{high})=0.80$. Priors: 0.25, 0.50, 0.25.

**Two different probabilities** (slides 29–30):

- $P(+\mid\text{high})=0.8$: if demand is high, the system says "+" in 80% of cases.
- $P(\text{high}\mid+)$: given that the system said "+", how likely is high demand? It is **not** 0.8, because the system also says "+" when demand is low or medium.

**Bayes' rule:**

$$
P(S_j\mid+)=\frac{P(+\mid S_j)\,P(S_j)}{P(+)},\qquad P(+)=\sum_jP(+\mid S_j)P(S_j).
$$

$$
P(+)=0.1\cdot0.25+0.4\cdot0.50+0.8\cdot0.25=0.025+0.200+0.200=0.425.
$$

| Scenario | P(Sⱼ \| +) | Calculation |
|---|---:|---|
| Low | 0.059 | 0.025 / 0.425 |
| Medium | 0.471 | 0.200 / 0.425 |
| High | 0.471 | 0.200 / 0.425 |

So after a positive signal the chance of high demand is **47.1%, not 80%**. For the negative signal: $P(-)=0.575$ and the posteriors are low 0.391, medium 0.522, high 0.087.

**Does the forecast change the decision** (slide 33)? Recompute EMV with the posteriors:

| Signal | EMV(A) | EMV(B) | EMV(C) | Choice |
|---|---:|---:|---:|---|
| Positive (+) | 3.26 | 5.66 | 4.18 | B |
| Negative (−) | 2.46 | 2.08 | −3.09 | A |

**EVSI** — value of the imperfect forecast:

$$
EV(\text{with signal})=0.425\cdot5.659+0.575\cdot2.461\approx3.82,\qquad EVSI=3.82-3.60=0.22\text{ M ₸}.
$$

The forecast is worth buying only if it costs less than 0.22 M. Note $EVSI\le EVPI$ (0.22 ≤ 1.90).

## 7. Sensitivity analysis (slides 35–36)

**Varying probabilities.** Keep P(low) = 0.25, let P(high) = q and P(medium) = 0.75 − q:

$$
EMV(B)=-3(0.25)+5(0.75-q)+7.4q=3+2.4q,\qquad EMV(A)=0.25+3.4\cdot0.75=2.8 .
$$

At q = 0.25, EMV(B) = 3.6. B beats A for every q ≥ 0 (with P(low) fixed at 0.25), so the choice between A and B is **robust** to this change.

**Varying the price** at medium demand (1 500 subscriptions), costs unchanged:

| Price/year | Profit A | Profit B | Profit C |
|---:|---:|---:|---:|
| 8 000 ₸ | 1.8 | 2.0 | −4.0 |
| 10 000 ₸ | 3.4 | 5.0 | −1.0 |
| 12 000 ₸ | 5.0 | 8.0 | 2.0 |

One-parameter analysis: demand is assumed not to react to price, which is a simplification.

## 8. What to check before a real decision (slide 37)

| Inputs | Model | Consequences |
|---|---|---|
| Subscriptions, conversion, student segments, willingness to pay, cost of AI queries | Correct costs, capacity, stability of probabilities, scenarios | Maximum loss, budget, checkpoints, ability to stop the launch |

## 9. Summary (slide 38)

1. There is no single best criterion. It depends on available information and attitude to risk.
2. The model must be transparent. Every number must follow from checkable assumptions.

CampusAI: by EMV → **B**, by Wald → **A**, by maximax → **C**.

## 10. Supplementary connections

- **Lecture 7 versus Lecture 8.** Lecture 7 ranks alternatives on several criteria with weights (WSM, TOPSIS, AHP). Lecture 8 has *one* criterion (profit) and several *states of the world*. In both, a score or EMV is relative to the model, not a guarantee.
- **WSM and EMV are the same formula.** Both are a weighted sum: WSM $S_i=\sum_jw_jr_{ij}$ with criterion weights, EMV $=\sum_jp_j\Pi_{ij}$ with scenario probabilities. Laplace is WSM-style averaging with equal weights.
- **Sensitivity:** Lecture 7 varies a criterion weight and finds a leader-change threshold (40.16%); Lecture 8 varies a probability q or α and finds switch points (α = 0.5 and 0.625).
- **Assignment 5:** the football risk model gives a probability of low playing time. The same logic applies: a risk score informs a decision, and a different attitude to risk (weight on risk 23% → 45%) can change the leader.

## Supplementary executable arithmetic

```python
import numpy as np

P = np.array([[1, 3.4, 3.4], [-3, 5, 7.4], [-9, -1, 11]])   # rows A,B,C; cols low, medium, high
p = np.array([.25, .5, .25])

print("EMV", P @ p)                                  # [2.8 3.6 0. ]
print("Wald", P.min(1), "maximax", P.max(1))
R = P.max(0) - P; print("regret", R.max(1))            # [7.6 4. 10.]
alpha = .6; print("Hurwicz", alpha*P.max(1) + (1-alpha)*P.min(1))   # [2.44 3.24 3.]
print("Laplace", P.mean(1).round(2))                 # [2.6 3.13 0.33]
evwpi = (P.max(0) * p).sum(); print("EVPI", evwpi - (P @ p).max())   # 1.9

lik = np.array([.1, .4, .8])                         # P(+ | scenario)
pp = lik * p; Pplus = pp.sum(); post = pp / Pplus
lm = 1 - lik; pm = lm * p; Pminus = pm.sum(); postm = pm / Pminus
ev = Pplus * (P @ post).max() + Pminus * (P @ postm).max()
print(Pplus, post.round(3), "EVSI", round(ev - (P @ p).max(), 3))      # 0.425 [0.059 0.471 0.471] 0.22
```

**Verification:** executed with NumPy; output matched slides 8, 11, 14–21, 24, 31, 33 and 34 (EMV 2.8/3.6/0, max regret 7.6/4/10, Hurwicz 2.44/3.24/3.00, EVPI 1.9, P(+) = 0.425, EVSI = 0.22).
