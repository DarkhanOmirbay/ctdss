# Lecture 9 — Intelligent DSS, multi-agent systems, optimization, scenarios and Monte Carlo

## Sources and reading map

Three supplied files, all in Russian:

| Source | Content |
|---|---|
| `Lecture_9_1_Intelligent_DSS_Multiagent_RU.pptx` | 29 slides. Intelligent DSS architecture, knowledge-based rules, ML, prediction vs decision, hybrid DSS, XAI, human-in-the-loop, knowledge graphs, LLM and RAG, multi-agent DSS. One inventory case runs through the deck |
| `Lecture_9_2_Optimization_Scenarios_MonteCarlo_RU.pptx` | 36 slides. LP / IP / MILP, a three-product purchasing model, multi-objective optimization, scenarios, what-if, sensitivity analysis, Monte Carlo, risk metrics, integrated architecture |
| `Lecture_9_3_Updated_Explained_RU.ipynb` | 19 cells. Python implementation of the purchasing model (`scipy.optimize.milp`), what-if table and a 100 000-run Monte Carlo, with saved outputs |

| Part | Slides | Coverage |
|---|---:|---|
| 9.1 | 1–5 | Learning outcomes, DSS vs Intelligent DSS, architecture, the inventory case |
| 9.1 | 6–13 | Knowledge-based DSS, IF–THEN rules, forward and backward chaining, ML in DSS, prediction ≠ decision, replenishment formula, hybrid DSS, budget constraint |
| 9.1 | 14–20 | Explainable AI, SHAP/LIME, explainable recommendation, human-in-the-loop, knowledge graph, LLM + RAG and its risks |
| 9.1 | 21–28 | Multi-agent DSS: roles, interaction, coordination strategies, conflict, when to use, quality checks, conclusions |
| 9.2 | 1–15 | Optimization: components, LP/IP/MILP/NLP/multi-objective, three-product MILP case, check of the optimum, multi-objective form, interpretation |
| 9.2 | 16–24 | Scenario analysis, what-if, sensitivity analysis |
| 9.2 | 25–35 | Monte Carlo: logic, triangular distribution, profit under random demand, risk metrics, what to compare, integrated architecture, summary, homework |

Every number in the three files was recomputed in Python and matches (section "Supplementary executable arithmetic"). Several formulas on the 9.2 slides exist only as images; they were reconstructed from the worked numbers and the notebook. Section 12.3 and the revision questions in section 14 are supplementary and marked as such. All figures are teaching examples, not data from a real company.

## 1. From classical DSS to Intelligent DSS (9.1, slides 3–4)

**Classical DSS** = data + analytical models + selection criteria; scenarios, optimization, multicriteria evaluation (Lectures 6–8). **Intelligent DSS** adds: knowledge, ML forecasts, adaptation, explanations, AI assistants and agents. Intelligence extends the support tools but does **not** remove the need to verify decisions.

Architecture (slide 4): **data sources → data preparation → ML / models → Decision Engine → recommendation**, with a **knowledge base** (rules, constraints, ontologies) and **human + explanation** (control, interpretation, feedback) around the chain. All components work with consistent data versions and verifiable logic.

## 2. The running case: inventory management (slide 5)

A retail chain plans next week's order. It must avoid both shortage and excess stock.

| Quantity | Value |
|---|---:|
| On-hand stock $I$ | 120 units |
| Demand forecast $D$ | 180 units |
| Safety stock $SS$ | 40 units |
| Expected receipts $R$ | 20 units |

**Safety stock** is extra stock held against unexpected events: demand increase, delivery delay, forecast error.

## 3. Knowledge-based DSS and rule-based reasoning (slides 6–8)

Chain: **facts → rule base → inference engine → recommendation**. Example knowledge: IF available stock is below the target level THEN propose replenishment.

Formal rule (slide 7):

$$
\text{IF }(I+R)<(D+SS)\ \text{THEN propose an additional order.}
$$

Here $(120+20)=140<(180+40)=220$, so an order is needed. Rule-based inference is **transparent**, but the quality of the decision depends on the quality of the rules.

| Inference | Direction | Example |
|---|---|---|
| **Forward chaining** | From known facts to consequences | "Stock 140 < 220" → "replenishment needed" |
| **Backward chaining** | From a hypothesis to the conditions that would prove it | "Is an order needed?" → "What are demand, stock, receipts?" |

(Rules, production systems and rule traces: Lecture 3.)

## 4. ML in DSS and the difference between prediction and decision (slides 9–11)

| ML task | Question in the inventory case |
|---|---|
| Classification | Will the delivery be delayed? |
| Regression | What demand volume is expected? |
| Forecasting | How will demand change by week? |
| Recommendation | Which products should be replenished first? |

**Prediction ≠ Decision.** The model **predicts** demand = 180 units. The DSS **recommends** ordering 80 units. The decision also takes into account stock, receipts, constraints, cost and risks.

**Replenishment formula (slide 11):**

$$
Q=\max(0,\ D+SS-I-R)=\max(0,\ 180+40-120-20)=80\ \text{units}.
$$

$D$ demand, $SS$ safety stock, $I$ on-hand, $R$ expected receipts. This is a simple rule; it ignores, for example, pack multiples and budget.

## 5. Hybrid DSS: ML + rules + constraints (slides 12–13)

Chain: **ML: demand 180 → rule: $Q=80$ → constraint check → final order.** The supplier sells in boxes of 20 units: 80 is already a multiple of 20, so if the budget allows, the recommendation does not change.

**Limited budget** (slide 13):

| Data | Value |
|---|---|
| Calculated need | 80 units |
| Purchase price | 1 500 ₸/unit |
| Available budget | 90 000 ₸ |
| Box multiple | 20 units |
| Full purchase cost | $80\times1500=120\,000$ ₸ |
| Maximum by budget | $90\,000/1500=60$ units |

**Recommendation: 60 units; uncovered need: 20 units.** The constraint changed the feasible alternative, so the decision differs from the original calculation. (A constraint, not a criterion, as in Lecture 7: first the feasible set, then the choice.)

## 6. Explainable AI and human-in-the-loop (slides 14–17)

**Why explain** (slide 14): understand why the system proposed an action; find data errors and unexpected dependencies; compare the recommendation with expert rules; give the specialist grounds to check or reject it.

**Interpretation tools (slide 15):**

| Level | Tool | Meaning |
|---|---|---|
| Global | **Feature importance** | Which features matter to the model as a whole |
| Global | **Partial dependence** | How the forecast changes when one feature changes |
| Local | **SHAP** | Contribution of each feature to one specific prediction relative to a baseline |
| Local | **LIME** | Approximate local explanation of the model's behaviour |

**A model explanation is not proof of a causal relationship.**

**An explainable recommendation (slide 16)** states: *Recommendation:* order 60 units. *Demand forecast:* 180. Without an extra order a shortfall against the target level is expected. *Calculated need:* 80. *Budget* limits the purchase to 60. *Residual risk:* shortage of 20 units against the target level. This ties to Lecture 5: recommendation, evidence, explanation, alternatives, uncertainty, consequences.

**Human-in-the-Loop (HITL), slide 17:** the system proposes → the specialist checks → the decision is approved → the result is recorded. **Control point:** with a high cost of error, a non-standard situation or a rule violation, the system **escalates the recommendation to a human**.

## 7. Knowledge graphs, LLM and RAG in DSS (slides 18–20)

**Knowledge graph** (slide 18): entities and typed relations, e.g. product, supplier, warehouse, store, region. "Supplier A → supplies → Product X; Product X → stored at → Warehouse 1; Warehouse 1 → serves → Store 2." (Lecture 3: triples, path = connectivity.)

**LLM and RAG as an interface to the DSS (slide 19):** employee question → document search (RAG) → LLM + tools → answer with sources. Example: "Why was the order reduced to 60 units?" The assistant receives the calculation, the budget and the purchasing rules and forms the explanation. **RAG** = Retrieval-Augmented Generation: answers augmented with information from external sources. The numerical engine computes; the LLM explains (Lecture 6).

**Risks of using an LLM in a DSS (slide 20):** unreliable facts and invented justifications; wrong interpretation of documents and numerical results; disclosure of sensitive data through wrong access settings; insufficient reproducibility and audit of actions. **Measures:** verifiable sources, structured tools, restricted rights, HITL.

## 8. Multi-agent DSS (slides 21–26)

**Multi-agent DSS:** several specialised agents interact to prepare and agree a decision. An agent is **not necessarily an LLM**: it can be a software module with given logic and tools.

**Roles in the inventory task (slide 22):**

| Agent | Function |
|---|---|
| Data Agent | Checks stock and receipts |
| Forecast Agent | Forecasts demand |
| Knowledge (Rules) Agent | Checks purchasing rules |
| Optimization Agent | Finds a feasible order |
| Explanation Agent | Explains the recommendation |
| Coordinator Agent | Reconciles results |

**Interaction scenario (slide 23):** Data: $I=120,\ R=20$ → Forecast: $D=180$ → Rules: $Q=80$ → Optimizer: $Q=60$ → Coordinator: final. Result: propose an order of 60 units, state the budget constraint and warn about the uncovered need of 20 units.

**Coordination strategies (slide 24):**

| Strategy | How | Advantage |
|---|---|---|
| Centralized | One coordinator distributes tasks and approves the combined output | Controllability |
| Decentralized | Agents exchange messages and agree actions | Autonomy |
| Hybrid | The coordinator sets the process; agents solve subtasks themselves | Balance of control and flexibility |

**Conflict of recommendations (slide 25):** the Forecast Agent says "to keep the target stock, order 80"; the Budget Agent says "the budget allows only 60". Resolution: **optimization under constraints + explicit recording of the compromise.**

**When a multi-agent architecture is justified (slide 26):**

| Use it if… | Do not complicate if… |
|---|---|
| The task splits into independent competences; different tools and rights are needed; several processes need coordination | One model plus a set of rules is enough; the process is short and deterministic; communication costs exceed the benefit |

## 9. Quality checks and conclusions of 9.1 (slides 27–28)

| What to check | Metrics |
|---|---|
| ML | MAE / RMSE / precision / recall, depending on the task |
| Decisions | Shortage, inventory cost, budget compliance, service quality |
| Explainability | Verifiability of sources, correctness of the reasons given |
| Agents | Latency, coordination errors, reproducibility, cost |
| Control | Logging, constraint tests, specialist feedback |

**Conclusions.** *Intelligent DSS* combines data, knowledge, analytical models and selection rules; a forecast is an input to the decision, not the decision. *Multi-agent DSS* distributes tasks among agents; coordination, control and explanation matter more than simply increasing the number of agents.

## 10. Optimization of decisions (9.2, slides 1–15)

**From prediction to decision (slide 3).** *Prediction* estimates future demand and uses sales history and ML; it forms input parameters. *Optimization* chooses purchase volumes, accounts for budget and warehouse, maximises profit.

**Components of an optimization model (slide 4):**

| Component | Question |
|---|---|
| Decision variables | What does the company control? |
| Objective function | What do we maximise or minimise? |
| Constraints | Which conditions are mandatory? |
| Feasible region | Which combinations are allowed? |
| Optimum | The best feasible option |

### 10.1 LP, IP, MILP, NLP and multi-objective (slides 5–6)

| Method | Full name | Main difference | Used for |
|---|---|---|---|
| **LP** | Linear Programming | All variables continuous; objective and constraints linear | Resources, plans |
| **IP** | Integer Programming | All variables integer | Purchases, units of equipment |
| **MILP** | Mixed-Integer Linear Programming | Some variables integer, some continuous; linear objective and constraints | Logistics, production |
| **NLP** | Nonlinear Programming | Nonlinear functions | Nonlinear dependencies |
| **Multi-objective** | Multi-Objective Optimization | Several, often conflicting, objectives at once | Profit + risk (a trade-off of goals) |

### 10.2 The case: three products (slides 7–13)

| Indicator | A | B | C |
|---|---:|---:|---:|
| Purchase price, ₸ | 1 000 | 1 500 | 2 000 |
| Selling price, ₸ | 1 400 | 2 200 | 3 000 |
| **Margin, ₸/unit** | 400 | 700 | 1 000 |
| Demand forecast, units | 40 | 30 | 20 |
| Warehouse space | 1 | 2 | 3 |

Resources and assumptions: budget 80 000 ₸; warehouse capacity 100 conventional units; sales are limited by the demand forecast; goods are bought in whole units. For the first calculation the whole order within demand is assumed **sold**. Margin = selling price − purchase price.

**Model (slides 9–10).** Variables: $x_1,x_2,x_3$ = quantity of A, B, C.

$$
\max Z=400x_1+700x_2+1000x_3
$$
$$
1000x_1+1500x_2+2000x_3\le 80\,000\quad(\text{budget})
$$
$$
x_1+2x_2+3x_3\le 100\quad(\text{warehouse})
$$
$$
0\le x_1\le40,\ \ 0\le x_2\le30,\ \ 0\le x_3\le20,\ \ x_1,x_2,x_3\in\mathbb Z
$$

All variables are integer, so this is an **IP** (a special case of MILP). Demand limits act as upper bounds on the variables.

**One optimal plan (slides 11–12): A = 25, B = 30, C = 5 units** (the slide labels these with "₸", but they are unit counts). Check:

| Check | Calculation | Result |
|---|---|---:|
| Cost | $25\,000+45\,000+10\,000$ | 80 000 ₸ (= budget) |
| Warehouse | $25+60+15$ | 100 (= capacity) |
| Profit | $10\,000+21\,000+5\,000$ | **36 000 ₸** |

Both resources are used completely, so both constraints are **active** (binding). The slide notes that the optimum has several equally good combinations; one is shown (section 12.3 lists them).

**Why not buy only C (slide 13)?** C has the highest profit per unit (1 000 ₸ vs 700 and 400), but: it costs 2 000 ₸, takes 3 storage places, and demand for C is capped at 20 units. Profit per unit alone does not decide the plan; the resource constraints do.

### 10.3 Multi-objective optimization (slide 14)

Goal 1: **max profit**. Goal 2: **min risk** of shortage and unsold stock. One way to combine them:

$$
\max F=w_1\cdot P_{norm}-w_2\cdot R_{norm},\qquad w_1+w_2=1.
$$

**Normalization is needed when criteria have different units** (money vs units of risk). This is the weighted-sum idea of Lecture 7 (WSM) applied inside an optimization model; the slide does not give the exact normalization formulas.

### 10.4 Interpretation (slide 15)

- The optimum is valid only under the given data and assumptions.
- Analyse the **active constraints**.
- A change of budget can change the optimal **structure** of the order.
- Check the robustness of the solution to forecast errors.
- The final choice remains with the responsible specialist.

## 11. Scenarios, what-if and sensitivity analysis (9.2, slides 16–24)

**Why one optimum is not enough (slide 17).** Known in the model: budget 80 000 ₸, warehouse 100, forecast A/B/C = 40/30/20. In reality may change: demand and purchase prices, delivery times, available budget.

**Three tools (slide 18):**

| Approach | Question | Result |
|---|---|---|
| **Scenario Analysis** | What will happen in a chosen scenario? | Comparison of possible futures |
| **What-if Analysis** | What if a parameter changes? | Reaction of the result |
| **Monte Carlo** | How do random fluctuations affect the result? | Distribution of results |

**Three company scenarios (slide 19):**

| Indicator | Pessimistic | Base | Optimistic |
|---|---:|---:|---:|
| Demand A | 25 | 40 | 50 |
| Demand B | 20 | 30 | 40 |
| Demand C | 10 | 20 | 30 |
| Budget | 70 000 ₸ | 80 000 ₸ | 90 000 ₸ |
| Warehouse | 90 | 100 | 110 |

**Two different kinds of scenario calculation (slide 20):**

| Fixed plan | Re-optimization |
|---|---|
| Keep the order 25/30/5 | Change the model parameters |
| Change the actual demand | Solve the MILP again |
| Evaluate the result of the decision already made | Compare the new optimal plans |

### 11.1 What-if table (slides 21–22)

Demand and prices stay the same; the optimization is **re-solved** for each condition:

| Condition | Plan A/B/C | Profit |
|---|---|---:|
| Base: budget 80 000, warehouse 100 | 25 / 30 / 5 | 36 000 ₸ |
| Budget 70 000 | 0 / 20 / 20 | 34 000 ₸ |
| Budget 90 000 | 40 / 30 / 0 | 37 000 ₸ |
| Warehouse 90 | 40 / 25 / 0 | 33 500 ₸ |
| Warehouse 110 | 5 / 30 / 15 | 38 000 ₸ |

These are **re-optimized** profits, not the profit of the fixed plan. Note how the plan structure changes: a bigger budget shifts the order toward cheap A and B; a tighter budget toward C, which has the highest margin per tenge of budget.

### 11.2 Sensitivity analysis (slides 23–24)

**Sensitivity analysis** shows how much the optimal result changes when one model parameter changes. Budget 80 000 → 90 000 (+12.5%) changes the optimal profit 36 000 → 37 000 (+2.78%):

$$
\text{sensitivity coefficient}=\frac{\%\Delta\text{ profit}}{\%\Delta\text{ budget}}=\frac{2.78\%}{12.5\%}=0.222.
$$

Meaning: for this change, +1% budget corresponds on average to about +0.222% optimal profit (an elasticity). It holds for this step, not for every budget level.

## 12. Monte Carlo (9.2, slides 25–31; notebook cells 8–17)

**Logic (slide 25):** set probabilistic models of the uncertain parameters → generate random demand many times → for each run compute sales and profit → analyse the distribution of results → estimate the probability of shortage or loss.

**Demand distributions (slide 26): triangular distribution** with minimum, most likely (mode) and maximum:

| Product | Minimum | Most likely | Maximum |
|---|---:|---:|---:|
| A | 20 | 40 | 60 |
| B | 15 | 30 | 45 |
| C | 5 | 20 | 35 |

The mode equals the earlier forecast. The minimum and maximum are **assumptions** (A ±20, B ±15, C ±15), not computed from history. The triangular distribution is convenient when only a rough minimum, most likely value and maximum are known, and it is a **teaching assumption**; on real data, estimate the parameters from sales history or forecast errors, account for seasonality and correlations (here A, B, C are generated independently).

**What is random and what is fixed:** the order 25/30/5 and the prices are fixed; **only demand is random**. So we test the robustness of an already chosen plan; we do not re-optimize in each run.

### 12.1 From random demand to profit (slides 27–30; notebook cells 12–13)

For ordered quantity $q$ and random demand $d$, per product:

$$
\text{sales}=\min(d,q),\quad \text{leftover}=q-\text{sales},\quad \text{shortage}=\max(d-q,0),
$$
$$
\text{profit}=\sum_i \text{sales}_i\cdot\text{sell price}_i-\sum_i q_i\cdot\text{buy price}_i.
$$

All purchases are paid upfront; **unsold stock has no salvage value** (a simplification).

- Slide 27, product A with 25 ordered: demand 20 → sell 20, 5 left; demand 40 → sell 25, 15 unmet; demand 60 → sell 25, 35 unmet.
- Notebook example: demand $[45,28,24]$, order $[25,30,5]$: sales $[25,28,5]$, leftover $[0,2,0]$, shortage $[20,0,19]$, revenue $25\cdot1400+28\cdot2200+5\cdot3000=111\,600$, cost 80 000, **profit 31 600 ₸**.
- Slide 30: the planned profit 36 000 assumed everything sold. When A's demand is below the order (5 units of A unsold), the actual profit falls to **29 000 ₸**. (The slide's other demand values are in an image; demand 20/30/20 reproduces 29 000.)

### 12.2 Risk metrics and results (slide 31; notebook cells 14–15)

The program repeats this calculation **100 000** times and gets a distribution of profits.

| Metric | Interpretation | Value for the plan 25/30/5 (seed 42) |
|---|---|---:|
| Expected profit | Mean of the simulations | 29 852.58 ₸ |
| Median | Half of the scenarios are below | 33 800 ₸ |
| Standard deviation | Spread of possible profit | 8 188.15 ₸ |
| 5th percentile | Lower quantile: only about 5% of scenarios are worse | 11 800 ₸ |
| Probability of loss | Share of scenarios with profit < 0 | 0.01% |
| Probability of shortage | Demand for some product exceeds the order | 99.99% |
| Probability of leftovers | Some ordered units unsold | 51.49% |
| VaR / Expected Shortfall | Threshold and severity of adverse losses | named on the slide, **not computed** in the notebook |

Interpretation: the plan was optimal for a **single** forecast, so it buys well below the most likely demand of A and C, which makes shortage almost certain; the expected actual profit (29 853) is below the planned 36 000. A zero or tiny probability of loss does **not** mean no risk: profit can fall, sales can be lost, stock can be excess. The probabilities depend on the assumed distribution and prices.

**Comparison of strategies on the same scenarios (notebook cells 16–17).** Use the **same** generated demand matrix so that differences come from the plans, not from a new random sample:

| Strategy | Order | Mean profit | P(loss) | 5th percentile |
|---|---|---:|---:|---:|
| Optimal (IP) | 25 / 30 / 5 | 29 852.58 | 0.01% | 11 800 |
| Cautious | 20 / 25 / 5 | 28 628.13 | 0.00% | 17 300 |
| Alternative | 40 / 20 / 0 | 24 709.79 | 0.07% | 10 400 |

Each plan is first checked against budget and warehouse. The optimal IP plan has the highest mean profit here, the cautious plan has the best 5th percentile: a **profit–risk trade-off**.

**What to compare in a DSS (slide 32).** Strategies: maximum profit, cautious purchase, maximum availability of goods. Indicators: expected profit, probability of loss, shortage and leftovers.

### 12.3 Supplementary: the optimum is not unique (not in the lecture)

The slide says several equally good combinations exist. Enumerating all integer plans within the constraints with profit exactly 36 000 gives **16 plans**, from $(25,30,5)$ to $(40,0,20)$ (each step: A +1, B −2, C +1). The solver returns $(25,30,5)$, but under the same Monte Carlo demand the 16 plans differ a lot:

| Plan A/B/C | Mean profit | 5th percentile |
|---|---:|---:|
| 25 / 30 / 5 (solver's answer) | 29 853 | 11 800 |
| 28 / 24 / 8 | 34 169 | 25 000 |
| **30 / 20 / 10** | **34 699** | 27 200 |
| 33 / 14 / 13 | 33 213 | 21 000 |
| 40 / 0 / 20 | 22 721 | −3 000 |

So "optimal" on the planned profit does not mean best under uncertainty: among equally optimal plans the Monte Carlo evaluation picks a better one (about +4 800 ₸ mean and +15 400 ₸ at the 5th percentile than the solver's first answer). This is the lecture's own conclusion, shown numerically: one optimum is not enough.

## 13. Integrated architecture and summary (slides 33–35)

**Integrated DSS architecture (slide 33):** Data + ML → forecast demand distributions → **Optimization Engine** → candidate purchase plans → **Scenario & Simulation Engine** → testing of plans → **Decision Evaluation** → profit, risk, constraints → **Human-in-the-Loop** → approval and correction.

**Summary (slide 34).** *Optimization:* how to find the best feasible plan? *Scenarios and Monte Carlo:* how robust is this plan under uncertainty?

**Homework (slide 35):** implement the MILP and check the optimal plan; build a what-if table for 3 budget values; run 10 000 Monte Carlo runs; compare at least two plans on the same random scenarios; justify the final decision by profit and risk.

## 14. Revision questions with answers (supplementary)

1. **Prediction vs decision?** Prediction: demand = 180. Decision: order 60 (after rules, budget, pack multiples). The decision also uses stock, receipts, constraints, costs and risks.
2. **Compute the replenishment $Q$.** $Q=\max(0,D+SS-I-R)=\max(0,180+40-120-20)=80$; with a 90 000 ₸ budget at 1 500 ₸/unit the maximum is 60.
3. **Forward vs backward chaining?** Forward goes from facts to conclusions; backward starts from a hypothesis and checks its conditions.
4. **Global vs local interpretation?** Global: feature importance, partial dependence. Local: SHAP, LIME. None of them proves causation.
5. **When does a rule send the case to a human?** High cost of error, a non-standard situation, a rule violation (HITL control point).
6. **Is an agent always an LLM?** No: a software module with logic and tools can be an agent.
7. **Centralized, decentralized, hybrid coordination?** One coordinator; message-passing agents; the coordinator sets the process and agents solve subtasks.
8. **When not to use multi-agent?** One model plus rules is enough, the process is short and deterministic, or communication cost exceeds the benefit.
9. **LP vs IP vs MILP?** All continuous; all integer; mixed. All have linear objective and constraints.
10. **Write the three-product model.** See section 10.2.
11. **Why not only product C?** Cost (2 000 ₸), space (3), and demand cap (20 units).
12. **What changes when the budget rises to 90 000?** The plan changes to 40/30/0 and profit rises to 37 000; sensitivity coefficient 0.222.
13. **What-if vs fixed-plan scenario?** What-if re-optimizes; a fixed-plan evaluation keeps the order and changes the demand.
14. **What is random in the Monte Carlo of the lecture?** Only demand; the order and prices are fixed.
15. **Why is the actual profit lower than 36 000?** Planned profit assumed everything sold; with random demand some ordered units stay unsold and some demand is lost.
16. **Why compare plans on the same random scenarios?** So differences come from the plans, not from a new sample.
17. **Does P(loss) = 0 mean no risk?** No: profit can still fall, and shortage and leftovers remain.

## 15. Revision summary and connections

An Intelligent DSS combines data, knowledge (rules, graphs), ML forecasts, optimization and human control; a forecast is an input, not the decision. Rules make recommendations transparent; constraints (budget, pack size) can change the final order; explanations (SHAP, LIME, a structured reasoned recommendation) support the specialist but do not prove causation; LLMs and RAG explain verified numerical results and need source checks and access control; a multi-agent design is worth its coordination cost only when the task really splits by competence. Optimization (LP, IP, MILP) finds the best feasible plan for given parameters; what-if re-optimizes under changed resources; sensitivity analysis measures the response of the optimum to one parameter; Monte Carlo evaluates a **fixed** plan under random demand and reports expected profit, spread, percentiles and probabilities of loss, shortage and leftovers. One optimum is never enough: among equally optimal plans, simulation can choose a more robust one.

Lecture 6 introduced DSS types, the decision cycle and the prediction/decision boundary; Lecture 7 gave multicriteria ranking (WSM), whose weighted-sum idea returns in the multi-objective form $F=w_1P_{norm}-w_2R_{norm}$; Lecture 8 treated risk and uncertainty with EMV and sensitivity, and Monte Carlo is the simulation counterpart of EMV over a continuous demand distribution; Lecture 5's agents, explanations and human oversight are the basis of sections 6–8. Assignment 5's Moneyball model used the same stack: ML forecasts, constraints, decision ranking, a budget-cut sensitivity test and a human verification step.

## Supplementary executable arithmetic

```python
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint

buy = np.array([1000, 1500, 2000]); sell = np.array([1400, 2200, 3000])
margin = sell - buy; space = np.array([1, 2, 3]); forecast = np.array([40, 30, 20])

# replenishment rule (9.1)
D, SS, I, R = 180, 40, 120, 20
print(max(0, D + SS - I - R), 90_000 // 1500)           # 80 60

def optimize(budget, capacity):
    r = milp(c=-margin, integrality=np.ones(3, dtype=int),
             bounds=Bounds(np.zeros(3), forecast),
             constraints=LinearConstraint(np.array([buy, space]), lb=[-np.inf]*2, ub=[budget, capacity]))
    q = np.rint(r.x).astype(int); return q.tolist(), int(margin @ q)

for name, b, c in [("base", 80_000, 100), ("b70", 70_000, 100), ("b90", 90_000, 100),
                   ("w90", 80_000, 90), ("w110", 80_000, 110)]:
    print(name, optimize(b, c))        # profits 36000, 34000, 37000, 33500, 38000

print((37_000 - 36_000) / 36_000 / ((90_000 - 80_000) / 80_000))   # 0.2222 sensitivity

order = np.array([25, 30, 5]); rng = np.random.default_rng(42)
d = rng.triangular([20, 15, 5], forecast, [60, 45, 35], size=(100_000, 3)).astype(int)
profit = np.minimum(d, order) @ sell - order @ buy
print(profit.mean(), np.median(profit), profit.std(ddof=1), np.percentile(profit, 5))
# 29852.58  33800.0  8188.15  11800.0
print(np.mean(profit < 0), np.mean((d > order).any(axis=1)))        # 0.00008  0.99994
```

**Verification.** All five what-if plans and profits, $Q=80$, the 60-unit budget cap, the 0.222 sensitivity coefficient, the Monte Carlo statistics (mean 29 852.58, median 33 800, standard deviation 8 188.15, 5th percentile 11 800, probability of leftovers 51.49%), the three-strategy table, the 31 600 ₸ example and the 29 000 ₸ example were recomputed and match the slides and the notebook. The 16 equally optimal plans and their simulated means in section 12.3 are supplementary computations (NumPy, seed 42) and are not in the lecture.
