# Cognitive Technologies and Decision Support Systems — Main Course Theory

This guide explains the main ideas from **Lectures 1–9** and how to use them in **Assignments 1–5** and the **final project**. Read it first to understand the whole course; use the individual lecture notes for complete slide coverage, original notebook code, diagrams and self-check answers.

The course asks one connected question:

> **How can a computer turn observations into useful, explainable decisions, while using knowledge, experience and human goals?**

The lectures move from cognitive functions, through their computational mechanisms, to systems that support decisions. The assignments follow the same progression: **analyze a system → design its architecture → implement cognitive components → formalize and compare decisions → apply a DSS to a real data problem → build one complete cognitive system with a DSS (final project)**.

Examples involving Ward describe the supplied educational prototype. They illustrate software concepts, not validated medical advice. Numerical ratings in Assignment 4 are synthetic; their calculated rankings are real calculations from those assumed inputs.

## How to use this guide

| If you need to… | Start with… |
|---|---|
| Understand what makes a system cognitive | Lecture 1 section |
| Explain perception, attention, memory and learning | Lecture 2 section |
| Design entities, relationships, rules and queries | Lecture 3 section |
| Explain reasoning and avoid unjustified conclusions | Lecture 4 section |
| Understand agents, assistants, explanations and oversight | Lecture 5 section |
| Define a decision problem and choose a DSS type | Lecture 6 section |
| Understand normalization, WSM and TOPSIS | Assignment 4 mathematics section |
| Compare WSM, WPM and TOPSIS, derive weights with AHP, find a leader-change threshold | Lecture 7 section |
| Decide under risk or uncertainty (EMV, Wald, Savage, Hurwicz, Laplace, EVPI, Bayes) | Lecture 8 section |
| Understand intelligent and multi-agent DSS, optimization, what-if and Monte Carlo | Lecture 9 section |
| Prepare or defend an assignment or the final project | Assignment guide and revision questions |

This document synthesizes the supplied course materials and assignment briefs. Worked bridges between lectures and assignments are teaching explanations, not quotations from slides. The root PDF named `CognitiveTechAndDecisionSupportSys_BiloshchytskaS_FULL_0001.pdf` is a scanned **syllabus**, not a full textbook; books listed in its bibliography were not supplied.

## 1. The course as one connected process

Consider a system helping a user evaluate a routine meal-related situation:

```text
Observations: sensor readings, meal text, photograph, user feedback
       ↓
Perception: turn those inputs into usable features and concepts
       ↓
Attention: identify what is relevant or needs review
       ↓
Memory + knowledge: retrieve history and apply known relationships
       ↓
Reasoning: derive a conclusion and explain its basis
       ↓
Decision support: compare feasible actions against goals and criteria
       ↓
Human choice and action
       ↓
Feedback: record what happened and inform the next cycle
```

This is a conceptual flow. Memory and knowledge can support several stages, and feedback can return to earlier stages. The final project implements exactly this flow as seven separate modules — Perception → Attention → Memory → Reasoning → Decision-making → Action → Learning — with a DSS in which the person makes the final choice ([explanation](final_exam/Ward2_Final_Project_Explanation.pdf)).

An **algorithm** is a procedure, such as calculating a weighted sum. A **model** represents a relationship or decision problem, such as a classifier or an action-ranking model. A **system** coordinates models, algorithms, data, storage, interfaces and people. A **cognitive architecture** describes how cognitive functions interact inside that system.

A system does not become cognitive simply because it calls a neural network. Conversely, a useful cognitive component can be implemented with explicit rules, a database or conventional code.

## 2. Lecture 1 — Cognitive functions and systems

### 2.1 What is cognition?

**Cognition** is acquiring, interpreting, storing and using information to understand a situation and guide behavior. Thinking is one part of cognition; perception, memory and learning also belong to it.

A **function** describes what something does. A **process** describes how it happens. For example, “remember the user's preference” is a function; “save a record, retrieve it and use it in the next recommendation” is a process.

The course distinguishes traditional fixed processing, learned classification/prediction, and broader cognitive systems that coordinate multiple functions. These are useful design distinctions, not a test of consciousness.

### 2.2 The ten functions you should be able to explain

| Function | Plain-English meaning | Example | Evidence that it actually exists |
|---|---|---|---|
| **Perception** | Interpret incoming observations | Extract food concepts from text or a photo | Input and structured output can be inspected |
| **Attention** | Prioritize relevant information | Select a significant event from many readings | A selection rule, score or attention calculation changes what is processed |
| **Memory** | Preserve and retrieve useful information | Recall a previous walking barrier | A saved record is retrieved and affects a later result |
| **Knowledge representation** | Organize concepts, facts and relationships | Represent actions and their applicability | A schema, graph, ontology or rule base can be queried |
| **Learning/adaptation** | Change future behavior using experience | Update a preference or train a model | State/parameters change, with an observable effect |
| **Reasoning** | Derive a conclusion from evidence and knowledge | Apply a rule to the current facts | A trace connects premises to conclusion |
| **Decision-making** | Select among alternatives | Choose which eligible option to recommend | Alternatives and the selection procedure are explicit |
| **Planning** | Construct an ordered sequence toward a goal | Arrange a sequence of practice exercises | A multistep plan with goals and dependencies exists |
| **Communication** | Exchange information meaningfully | Explain the result and receive feedback | A working input/output interaction exists |
| **Self-evaluation/reflection** | Check results and revise when needed | Detect an unmet requirement and correct the answer | A check produces a correction or justified stopping decision |

One component may implement several functions. Several components may be needed for one function. A function can also be partial: a system may save data but never retrieve it, or generate plans without checking whether they succeed.

### 2.3 Prediction, decision, planning and action are different

Suppose a model predicts that equipment may fail soon.

- **Prediction:** estimates what may happen.
- **Decision:** chooses whether to inspect, stop, repair or monitor it.
- **Planning:** organizes the chosen work into a sequence.
- **Action:** performs the inspection or other operation.

The prediction alone cannot determine the decision. Cost, available alternatives, consequences and constraints also matter.

### 2.4 How to analyze a cognitive system

For every claimed function, ask: **What input does it receive? What mechanism performs it? What output proves it worked? What are its limitations?**

Avoid marking every function “yes” because a product uses AI. An architecture proposal establishes intended capability; source code, demonstrations and evaluations establish different levels of implementation evidence.

**Assignment connection:** Assignment 1 uses this ten-function analysis. The earlier Corti materials and Ward materials are different system analyses; claims about Corti or another product are not measured results for Ward.

Detailed notes: [Lecture 1](lecture1/theory.md).

## 3. Lecture 2 — Perception, attention, memory and learning

### 3.1 Perception: from raw data to usable representations

A typical perception pipeline is:

**Acquire → validate/clean → preprocess → extract features → interpret.**

Raw data are not yet a useful description of the situation. A photo contains pixels; a perception model may produce object labels. A time series contains measurements; processing may produce a trend, missing-data flags or an event.

| Input | Typical processing | Useful output |
|---|---|---|
| Image | Resize/normalize, CNN or ViT inference | Features or candidate labels |
| Text | Tokenization, rules or language models | Concepts, entities or embeddings |
| Speech | Automatic speech recognition | Transcript |
| Sensor readings | Validation, alignment, filtering | Cleaned series, quality indicators, trends |
| Multiple modalities | Combine complementary evidence | A richer but still uncertain interpretation |

**CNN — Convolutional Neural Network:** filters process local image regions and produce feature maps. A filter has learned values only if it has been trained. The lecture's randomly initialized convolution illustrates shapes and operations; it is not a trained recognizer.

**ViT — Vision Transformer:** an image is divided into patches represented as vectors, and attention relates those patches.

**Pretrained inference** uses parameters learned earlier. **Training** changes parameters using data and an objective. Running a pretrained photo model on a new image is not training that model.

### 3.2 Embeddings and similarity

An **embedding** represents an item as a numerical vector. Useful relationships can be reflected in the vectors' geometry. A text embedding can support finding documents similar to a query.

For nonzero vectors $a$ and $b$, cosine similarity is:

$$
\operatorname{cos}(a,b)=\frac{a\cdot b}{\|a\|_2\|b\|_2}.
$$

The dot product multiplies corresponding coordinates and sums them. The vector norm measures length. Cosine measures direction similarity: 1 means the same direction, 0 orthogonal directions, and −1 opposite directions. A zero vector needs special handling because its norm is zero.

**Worked teaching example:** for $a=(1,0)$ and $b=(1,1)$, cosine similarity is $1/\sqrt{2}\approx0.7071$. This is a geometric similarity, not a 70.71% probability that two statements are true or equivalent.

### 3.3 Attention: selecting what matters

The word has two useful meanings in system design:

- **Application-level attention:** a rule or score prioritizes events, messages or data.
- **Neural attention:** vector computations determine how representations combine information.

A hand-written event score is not automatically a Transformer attention layer.

Neural attention uses **queries** Q (what is being sought), **keys** K (what is matched against) and **values** V (what information is combined):

$$
A=\operatorname{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right),\qquad O=AV.
$$

Here $d_k$ is the query/key dimension. Dot products measure compatibility; scaling moderates their magnitude; softmax turns each row into nonnegative weights summing to 1; the final multiplication computes a weighted combination of values.

For one score row, $\operatorname{softmax}(z)_i=e^{z_i}/\sum_j e^{z_j}$.

- **Self-attention:** Q, K and V come from the same sequence.
- **Cross-attention:** queries come from one representation and keys/values from another.
- **Multi-head attention:** several learned projections capture different relationships.

Attention weights are computational quantities. They do not demonstrate awareness and are not, by themselves, a complete causal explanation.

### 3.4 Memory: what is stored, and how is it used?

| Kind | What it means | Example |
|---|---|---|
| Parametric memory | Information distributed across trained parameters | Patterns learned by a language model |
| Working/contextual memory | Information available for the current task | Current constraints and recent readings |
| External memory | Explicit storage outside the model | SQL records, documents, vector database or graph |
| Episodic memory | Records of past interactions/events | A rejected suggestion and the reason |
| Semantic memory | General concepts and facts | Domain definitions and relations |

These categories overlap: episodic and semantic information can both be stored externally. Storage technology and cognitive role are different dimensions.

A complete memory process includes **write → retain → retrieve → use**. Saving a log alone does not show that the system learns from it. To demonstrate memory, compare a later decision with and without the relevant stored information.

**RAG — Retrieval-Augmented Generation:** retrieve relevant material, add it to model context, then generate an answer. Retrieval does not necessarily change the model's weights. Exact records may be better retrieved by SQL than by approximate vector similarity.

### 3.5 Learning and adaptation

| Approach | Where the learning signal comes from |
|---|---|
| Supervised learning | Examples with target labels |
| Self-supervised learning | Targets constructed from the data itself |
| Reinforcement learning | Rewards from actions and outcomes |
| Fine-tuning | Additional training of an already trained model |
| In-context learning | Examples in the current context; no parameter update required |

In reinforcement learning, a **state** describes the situation, an **action** changes or responds to it, a **reward** evaluates an outcome, and a **policy** selects an action. Receiving user feedback does not automatically mean an application implements reinforcement learning.

**Representation learning** learns useful features. **Continual learning** updates across ongoing tasks/data; **catastrophic forgetting** is degradation of earlier capabilities after later updates.

For Ward, remembering that walking is unsuitable at work can change the next recommendation without retraining a neural network. Call this preference-based adaptation and explain the actual mechanism.

**Assignment connection:** Assignment 2 specifies these components and data flows; Assignment 3 must show them operating on concrete inputs.

Detailed notes and original code: [Lecture 2](lecture2/theory.md).

## 4. Lecture 3 — Knowledge representation and cognitive architecture

### 4.1 Data, information and knowledge

- **Data:** recorded values, such as `15`.
- **Information:** contextualized data, such as “this option requires 15 additional minutes.”
- **Knowledge:** a relationship or rule, such as “an option requiring more time than the hard limit is ineligible.”

**Knowledge representation** makes concepts, facts and rules available in forms a program can store, query and reason with.

### 4.2 Main representation approaches

| Representation | Main idea | Simple example |
|---|---|---|
| Logic | Formal statements with inference rules | Every student is a person; Anna is a student |
| Production rules | IF conditions THEN conclusion/action | IF walking is unavailable THEN exclude the walk |
| Semantic network | Concepts connected by named relations | Dog —is-a→ Animal |
| Frames | Objects with slots, values and defaults | Student: name, program, courses |
| Ontology | Shared classes, properties and axioms | Student is a subclass of Person |
| Knowledge graph | Entities connected by typed factual relationships | Anna —studies→ AI |
| Embeddings | Continuous vectors supporting similarity | Similar document vectors |
| Parametric/neural knowledge | Distributed patterns in model weights | Features learned during training |

An **ontology** defines what kinds of things and relationships exist; a **knowledge graph** often records particular entities and facts using that vocabulary. They can be used together.

A Python dictionary or class can illustrate structured knowledge, but does not automatically provide ontology reasoning. A graph can store relationships without deriving any conclusions.

### 4.3 Entities, relationships and rules

An **entity** is something represented, such as a person, meal or action. A **relation** connects entities with meaning. A fact can be expressed as a triple:

`(subject, relation, object)`

For example: `(user_1, reported_barrier, walking_at_work)`.

A **query** retrieves information, such as all actions associated with a condition. A **rule** derives a conclusion or decision from facts. A **rule trace** records which conditions matched and which conclusions followed.

The difference matters: a connected path in a graph proves connectivity. It does not automatically prove causality, logical entailment or suitability of an action.

### 4.4 A small logical inference

$$
\forall x\,[Student(x)\rightarrow Person(x)],\qquad Student(Anna)
\quad\Rightarrow\quad Person(Anna).
$$

`Student(x)` and `Person(x)` are predicates. The universal quantifier $\forall$ means “for every.” The conclusion follows by applying the general rule to Anna.

A Boolean symbol named `Student_Anna` can model that specific proposition, but is not itself a general first-order predicate with variables and quantifiers. Explain what your demonstration actually implements.

### 4.5 Cognitive architecture

A cognitive architecture connects perception, attention, memory, knowledge, reasoning and action so information can affect behavior. The lectures introduce SOAR and ACT-R as architecture examples; you do not need to implement an entire research architecture to demonstrate the course concepts.

A useful architecture diagram names components, shows directional data flows and labels what crosses each connection. “AI → database → answer” is too vague to explain how the system works.

**Assignment connection:** Assignment 3 requires explicit knowledge entities, rules and queries. A graph picture is supporting evidence; executable queries and fired-rule traces demonstrate the behavior.

Detailed notes and examples: [Lecture 3](lecture3/theory.md).

## 5. Lecture 4 — Reasoning, heuristics and biases

### 5.1 Five reasoning types

| Type | How it works | Example | How strong is the conclusion? |
|---|---|---|---|
| Deduction | Apply a general rule to a case | All students are people; Anna is a student | Guaranteed if premises are true and inference valid |
| Induction | Generalize from observations | Several similar cases had the same outcome | Revisable; depends on representative evidence |
| Abduction | Propose an explanation for an observation | The road is wet; perhaps it rained | A hypothesis; other causes may exist |
| Analogy | Transfer an expectation from relevant similarities | Similar equipment may behave similarly | Depends on whether the similarities matter |
| Causal reasoning | Investigate how changing a cause affects an outcome | Determine whether an intervention changes performance | Requires evidence beyond association alone |

A valid deduction can still begin with false premises. A persuasive explanation can still be only a hypothesis.

**Correlation is not causation.** A different meal followed by a lower recorded response does not establish that recommending the meal caused improvement. Timing, activity, prior conditions and other differences may matter. Replay data cannot reveal how the same future would have changed if the user had followed a new suggestion.

### 5.2 Heuristics and bounded rationality

A **heuristic** is a simplified strategy, such as choosing a busy restaurant as a proxy for quality. It can be useful without guaranteeing the best result.

**Bounded rationality** recognizes limited time, information and processing capacity. **Satisficing** means accepting an option that meets thresholds rather than searching for a proven global optimum.

Fast, intuitive thinking and slower analytical thinking have different strengths. Use explicit checks when decisions are unfamiliar, ambiguous or consequential; slow reasoning can also be wrong if its assumptions are wrong.

### 5.3 Biases to recognize in assignments

| Bias | Typical mistake | Better practice |
|---|---|---|
| Anchoring | Let the first number dominate judgment | Examine independent criteria and alternatives |
| Confirmation bias | Search only for evidence supporting the preferred answer | Look for disconfirming cases |
| Availability | Treat memorable examples as representative | Check actual frequencies and datasets |
| Framing | Change judgment because equivalent facts are worded differently | Compare under the same wording and criteria |
| Loss aversion | Give losses disproportionate influence | Make tradeoffs explicit |
| Overconfidence | Express more certainty than evidence supports | Separate confidence from verification |
| Status-quo bias | Prefer a familiar approach without comparison | Evaluate meaningful alternatives |
| Automation bias | Accept a machine recommendation without checking | Inspect inputs, assumptions and exceptions |

AI behavior can resemble these patterns without having the same psychology as a person. A model does not literally feel loss aversion merely because it responds differently to loss-oriented wording.

**Assignment connection:** explain why a score is meaningful, what information is missing and how a human can challenge it. An anomaly is not proof of harm; a precise-looking score is not automatically a calibrated probability.

Detailed notes: [Lecture 4](lecture4/theory.md).

## 6. Lecture 5 — Agents, assistants and explainable systems

### 6.1 A model is one component; an agent coordinates action

An **AI agent** observes an environment, selects actions toward a goal, observes their results and may revise its plan:

**Observe → plan → act → evaluate → replan.**

A cognitive assistant supports a person's intellectual work through context, knowledge, memory, reasoning and tools. An agent may operate through a chat interface, but the chat interface alone does not prove agent behavior.

Example: generating a paragraph about papers is different from searching for papers, checking dates, extracting evidence, comparing methods and producing a source-grounded table.

A useful agent needs a goal, constraints, tools, state/memory, observable action results and a stopping/evaluation rule. Claiming to have performed a check is not evidence of performing it.

### 6.2 Combining neural and symbolic methods

A practical hybrid pattern is:

**Neural perception → structured facts → explicit rules/constraints → explained output.**

Neural models can interpret noisy images or speech. Rules and graphs can express particular relationships, conditions and restrictions. This is a useful introduction to **neuro-symbolic AI**; connecting such components does not establish that every neuro-symbolic technique is present.

### 6.3 Explainability and reliability

**XAI — Explainable AI** aims to make system behavior understandable for its intended users. A useful explanation should connect to the process that produced the result.

For rules, show the relevant facts and fired rules. For a ranking, show inputs, weights, normalization, contributions, excluded alternatives and sensitivity. A fluent story that does not match the computation is not a faithful explanation.

**Capability** asks whether the system can do something. **Reliability** asks how consistently it does it under relevant conditions. One successful demonstration is not enough to establish general reliability.

### 6.4 Human oversight

- **Human-in-the-loop:** a person participates before the consequential action.
- **Human-on-the-loop:** the system acts while a person monitors and can intervene.
- **Human-out-of-the-loop:** no per-decision human participation.

Meaningful review requires understandable evidence and a real opportunity to change the decision. A person automatically accepting a score is still vulnerable to automation bias.

**Assignment connection:** Ward's ranking demo is a decision-support tool. It does not need an autonomous agent or an LLM to calculate WSM/TOPSIS. The human can inspect the assumptions, change weights and make the final choice.

Detailed notes: [Lecture 5](lecture5/theory.md).

## 7. Lecture 6 — Formal decision problems and DSS

### 7.1 The parts of a decision problem

| Element | Question it answers | Ward ranking example |
|---|---|---|
| Decision maker | Who has authority to choose? | The user |
| Objective | What should the choice achieve? | Find a feasible suggestion that fits the situation/preferences |
| Alternatives | What options can be chosen? | Five routine coaching actions |
| Criteria | How will options be compared? | Relevance, preference, support, time, effort |
| Units/directions | What does each value mean, and which way is better? | Minutes are a cost; relevance points a benefit |
| Constraints | What makes an option unacceptable? | Walking unavailable, missing prerequisite, hard time limit |
| Consequences | What might follow from the choice? | Time burden, preparation, acceptance or practical difficulty |
| Information | What evidence and assumptions support comparison? | Explicitly synthetic scenario ratings |

A **benefit criterion** is preferred larger. A **cost criterion** is preferred smaller. “Cost” can mean time, effort or exposure, not only money.

A **weight** expresses relative importance within a specific model. A **constraint** determines feasibility. A high weighted score must not compensate for violating a hard constraint.

### 7.2 Classifications that must not be confused

**Structuredness** describes how clearly the procedure is defined:

- Structured: rules and calculations are well specified.
- Semi-structured: a formal model is combined with human judgment.
- Unstructured: no agreed complete procedure exists.

**Knowledge of outcomes** is a separate dimension:

- Certainty: outcomes treated as known under stated assumptions.
- Risk: outcomes and probabilities specified.
- Uncertainty: important outcomes or probabilities are not reliably known.

A structured calculation can contain uncertainty. Ward's matrix arithmetic is deterministic, but assigning ratings and judging consequences makes the overall problem semi-structured.

When probabilities are defined, expected value is $E[X]=\sum_s p_sx_s$, where $p_s$ is scenario probability and $x_s$ its payoff. The lecture's probabilities `(0.4, 0.4, 0.2)` and profits `(30, 10, −15)` million give **13 million expected profit**. This average is not a guaranteed realized outcome.

### 7.3 Simon's decision cycle

1. **Intelligence:** recognize and investigate the problem.
2. **Design:** construct alternatives, criteria and models.
3. **Choice:** compare feasible options and select.
4. **Implementation and feedback:** act, observe consequences and revise.

Here “intelligence” means problem discovery. The stages can repeat as new information changes the problem.

### 7.4 Decision support systems

A **DSS** is an interactive system that helps a person make a decision using data, models, knowledge and an interface. Its recommendation does not remove the decision maker's responsibility.

| DSS type | Main emphasis | Example |
|---|---|---|
| Data-driven | Querying and exploring data | Drill down sales by region/product |
| Model-driven | Mathematical models, simulation or optimization | WSM/TOPSIS action ranking |
| Knowledge-driven | Explicit expertise and rules | Check action eligibility |
| Document-driven | Retrieve and interpret documents | Compare evidence across reports |
| Communication-driven | Support group discussion/coordination | Group voting and deliberation |

These types can coexist. Classify a system by its dominant decision-support mechanism and explain the supporting mechanisms.

### 7.5 Four levels of analytics

**Descriptive:** what happened? **Diagnostic:** why might it have happened? **Predictive:** what may happen next? **Prescriptive:** which action should be considered?

A forecast does not automatically answer a prescriptive question. Choosing an action additionally requires objectives, alternatives, consequences, constraints and preferences.

Detailed notes: [Lecture 6](lecture6/theory.md).

## 8. Assignment 4 mathematics — From a matrix to a ranking

This section connects Lecture 6's decision framework to the assignment's required calculations. The detailed numerical policies are implementation choices documented in the Assignment 4 plan; they are not the only possible policies for every DSS.

### 8.1 Decision matrix and weights

Let $x_{ij}$ be alternative $i$'s value on criterion $j$. Rows are alternatives; columns are criteria. Weights satisfy $w_j\ge0$ and $\sum_jw_j=1$.

The implemented teaching example is:

| Alternative | Relevance ↑ | Preference ↑ | Support ↑ | Time, min ↓ | Effort ↓ |
|---|---:|---:|---:|---:|---:|
| A1 Walk | 9 | 6 | 7 | 15 | 6 |
| A2 Meal alternative | 8 | 9 | 8 | 10 | 5 |
| A3 Meal order | 7 | 7 | 5 | 2 | 2 |
| A4 Starch portion | 8 | 5 | 6 | 1 | 4 |
| A5 Water alternative | 6 | 8 | 6 | 1 | 1 |
| **Weight** | **0.30** | **0.25** | **0.20** | **0.15** | **0.10** |

All inputs are **illustrative**, including time estimates. Non-time values use 0–10 points. Support concerns information about applicability, not clinical effectiveness. Treating rating differences numerically is a modeling assumption; purely ordinal labels do not automatically justify this arithmetic.

The calculation sequence is:

**Validate → apply gates/constraints → form eligible matrix → normalize → calculate scores → rank → explain and compare.**

### 8.2 Why normalize?

You cannot meaningfully add minutes to preference points without specifying a common representation. **Normalization** rescales criteria so a mathematical comparison is possible. Different normalization choices express different assumptions and can change results.

Use only eligible alternatives when calculating ranges, norms and ideal points. An excluded option should not secretly influence the ranking of feasible options.

### 8.3 WSM — Weighted Sum Model

For criterion $j$, let $a_j$ be its minimum and $b_j$ its maximum over eligible alternatives. Min–max utilities are:

$$
u_{ij}=\frac{x_{ij}-a_j}{b_j-a_j}\quad\text{for a benefit},\qquad
u_{ij}=\frac{b_j-x_{ij}}{b_j-a_j}\quad\text{for a cost}.
$$

Both formulas make **larger utility better**. Then:

$$
S_i=\sum_jw_ju_{ij}.
$$

Each term is one criterion's contribution to the total. This is a compensatory model: a low utility on one criterion can be offset by a higher one on another. That is why hard constraints must be checked first.

**Worked A2 example:** relevance ranges from 6 to 9, so A2's utility is `(8−6)/(9−6)=2/3`. Time ranges from 1 to 15 minutes, so its cost utility is `(15−10)/(15−1)=5/14`.

A2's complete utility vector is `(2/3, 1, 1, 5/14, 1/5)`. Therefore:

$$
S_{A2}=0.30(2/3)+0.25(1)+0.20(1)+0.15(5/14)+0.10(1/5)
\approx\mathbf{0.723571}.
$$

The score is a weighted utility under these assumptions, not a probability of success.

### 8.4 TOPSIS — Technique for Order Preference by Similarity to Ideal Solution

TOPSIS prefers an option close to an ideal best point and far from an ideal worst point. These points can combine values from different alternatives; neither must be a real available option.

**Step 1: vector-normalize the raw matrix.**

$$
n_j=\sqrt{\sum_i x_{ij}^2},\qquad r_{ij}=x_{ij}/n_j.
$$

**Step 2: apply weights.** $v_{ij}=w_jr_{ij}$.

**Step 3: construct the ideals.** For benefits, best is the maximum weighted value and worst is the minimum. For costs, best is the minimum and worst is the maximum.

**Step 4: calculate distances.**

$$
D_i^+=\sqrt{\sum_j(v_{ij}-v_j^+)^2},\qquad
D_i^-=\sqrt{\sum_j(v_{ij}-v_j^-)^2}.
$$

Here $v_j^+$ and $v_j^-$ are the ideal best/worst coordinates. The distances measure separation in weighted criterion space.

**Step 5: calculate closeness and rank descending.**

$$
C_i=\frac{D_i^-}{D_i^++D_i^-}.
$$

For A2 in this matrix, $D^+\approx0.088110069$, $D^-\approx0.093175593$, so $C\approx\mathbf{0.513971}$.

Do not use the WSM utility matrix as TOPSIS input when claiming to implement this vector-normalized procedure. The two methods here intentionally use different normalization.

### 8.5 Compare the results, not just the winners

| ID | WSM score | WSM rank | TOPSIS closeness | TOPSIS rank |
|---|---:|---:|---:|---:|
| A1 | 0.495833 | 3 | 0.309256 | 5 |
| A2 | 0.723571 | 1 | 0.513971 | 4 |
| A3 | 0.444286 | 5 | 0.654345 | 2 |
| A4 | 0.456667 | 4 | 0.612638 | 3 |
| A5 | 0.504167 | 2 | 0.690744 | 1 |

WSM rewards A2's strong preference/support after stretching every observed range to 0–1. TOPSIS uses different relative spreads and Euclidean distances, making A5's low time/effort particularly important. Identical nominal weights do not produce identical tradeoffs across these methods.

The disagreement is a result to explain, not automatically a bug. Do not average the two scores as though they had identical meanings. A decision maker should inspect both models and test whether conclusions remain stable under plausible changes.

**Sensitivity analysis** changes assumptions, weights or values to see whether the conclusion changes. In this example, time-focused weights `(0.10,0.10,0.10,0.50,0.20)` make A5 first in both methods. Relevance-focused weights `(0.70,0.10,0.10,0.05,0.05)` make A1 first in both.

### 8.6 Edge cases are part of the model

| Situation | Policy used in the Ward demo |
|---|---|
| Missing, nonnumeric, nonfinite or out-of-range values | Reject with an explanatory error; no imputation |
| Negative, incomplete or all-zero weights | Reject |
| Weight sum materially different from 1 | Reject; normalization requires an explicit user action |
| Sum within `1e-9` of 1 | Canonicalize the small floating-point residue |
| Constant criterion | WSM utility 0.5; TOPSIS contributes no distance; retain weight |
| Zero vector norm | Set that TOPSIS normalized column to zero |
| Total TOPSIS distance ≤ `1e-15` | Closeness 0.5; no numerical separation |
| Tied scores | Competition ranks, e.g. 1,1,3, using `1e-9` tolerance against the group's highest score |
| No eligible alternatives | No ranking |
| One eligible alternative | Neutral scores 0.5, rank 1; label as the only option |

Use unrounded scores to rank. Changing the feasible set can change normalization references and rankings. Document these policies so another person can reproduce the result.

Full specification and calculations: [Assignment 4 plan](week4/assignment4_plan.md). Working application instructions: [Ward Decision Lab README](week4/ward_mcdm_demo/README.md).

## 9. Lecture 7 — Beyond WSM and TOPSIS: WPM, AHP and sensitivity analysis

Lecture 7 completes the classical multicriteria DSS of section 8 with one worked example. Four suppliers A–D are
compared on price ↓, quality ↑, delivery time ↓ and reliability ↑, with equal weights 0.25.

### 9.1 The lecture's normalization and the same pipeline

The lecture uses **ratio normalization**: $r_{ij}=x_{ij}/\max_i x_{ij}$ for benefits and
$r_{ij}=\min_i x_{ij}/x_{ij}$ for costs. The best value gets 1, and the worst keeps its proportion of the best
instead of becoming 0.

| Method | D | B | A | C |
|---|---:|---:|---:|---:|
| WSM (ratio) | **0.9035** | 0.8542 | 0.8472 | 0.8295 |
| TOPSIS closeness | **0.7100** | 0.5834 | 0.4397 | 0.3384 |
| WPM | **0.8996** | 0.8486 | 0.8324 | 0.7998 |

The three methods agree here: **D → B → A → C**.

**Ratio versus min–max.** Ratio normalization asks "what proportion of the best?", while the min–max of section 8
asks "where in the observed range?". Ratios need values where 0 means "none". $\min/x$ is undefined when a cost
is 0, which is why Ward's final project uses min–max. Changing the normalization alone can change a winner, so
state it with every result.

### 9.2 WPM — the weighted product model

$$
P_i=\prod_j r_{ij}^{\,w_j}
$$

The aggregation is geometric, so a weak value lowers the score more than in WSM. Example: two scores, 1 and 0.1,
with weights 0.5 each give WSM $=0.55$ but WPM $=\sqrt{0.1}\approx0.316$. WPM needs positive,
ratio-meaningful values: "8 versus 4 means twice the quality" must actually be true.

### 9.3 AHP — weights from pairwise comparisons

AHP (Saaty) builds a hierarchy (goal → criteria → alternatives) and asks for pairwise judgments on the 1–9 scale.
The judgments go into a reciprocal matrix, so $n$ criteria need only $n(n-1)/2$ of them. Weights are the
normalized **row geometric means**; the principal eigenvector is the classical alternative.

| | Price | Quality | Time | Reliability |
|---|---:|---:|---:|---:|
| AHP weight | 0.1411 | **0.4550** | 0.1411 | 0.2627 |

**Consistency.** $\lambda_{\max}\approx4.0104$, $CI=(\lambda_{\max}-n)/(n-1)\approx0.00345$ and
$CR=CI/RI\approx0.00384$, with $RI=0.90$ for $n=4$. This is acceptable, since the usual rule is
$CR\le0.10$. A low CR shows the judgments are **consistent**, not that they are **right**.

With the AHP weights, WSM picks **C** (0.9038) instead of D: quality now carries 45.5 % of the weight.

### 9.4 Sensitivity analysis and the leader-change threshold

Let reliability's weight be $t$ and split the rest equally, $(1-t)/3$ each. Every WSM score is then a straight
line in $t$:

$$
S_A(t)\approx0.7963+0.2037\,t,\qquad S_D(t)\approx0.9454-0.1676\,t,\qquad
t^*=\frac{0.9454-0.7963}{0.2037+0.1676}\approx0.4016 .
$$

Below **40.16 %** D leads; above it A leads. Also vary:
- input values;
- expert judgments;
- the normalization;
- the aggregation method.

A **robust** recommendation survives a reasonable range. If a small change flips the leader, present the close
options and the conditions for each.

### 9.5 Forming the problem and interpreting the result

- **Constraints before ranking.** With a budget of 100, C (price 110) is infeasible, whatever its quality.
  "Delivery within 5 days" is a constraint; "prefer shorter delivery" is a criterion.
- **Dominance.** An alternative that is no better anywhere and worse somewhere can be dropped.
- **Criteria** must be linked to the goal, operationalized (for example, "orders on time in 12 months, %"),
  one-directional and not double-counted.
- **Weights.** Options are equal weights, direct points, ranking, AHP, **swing weighting** ("is going from the worst
  to the best price worth more than from the worst to the best quality?") and data-driven weights.
- **Seven limits:**
  1. first place holds only under the model's conditions;
  2. a score is not a probability;
  3. numbers from different methods are not comparable;
  4. a tiny gap is not a real advantage;
  5. a high total can hide an unacceptable value;
  6. data quality and model design matter;
  7. adding an alternative can reorder the others.

Detailed notes: [Lecture 7](lecture7/theory.md).

## 10. Lecture 8 — Decisions under risk and uncertainty

| Situation | What is known | Approach |
|---|---|---|
| Certainty | The outcome of each alternative | Maximize the result |
| Risk | Outcomes **and** credible probabilities | Expected value (EMV) |
| Uncertainty | Outcomes without reliable probabilities | Decision criteria that encode an attitude to risk |

**The CampusAI case.** A study web service sells a yearly subscription.
- Price $P=10\,000$ ₸; variable cost $V=2\,000$ ₸.
- Three launch strategies with capacity $K$ and fixed cost $F$: A pilot (800, 3 M), B staged (1 800, 7 M) and
  C full (3 500, 13 M).
- Profit $\Pi=(P-V)\cdot\min(D,K)-F$.

| Strategy | Low (500) | Medium (1 500) | High (3 000) |
|---|---:|---:|---:|
| A — pilot | 1.0 | 3.4 | 3.4 |
| B — staged | −3.0 | 5.0 | 7.4 |
| C — full | −9.0 | −1.0 | 11.0 |

Profits are in M ₸.

### 10.1 Risk: expected monetary value

$EMV_i=\sum_j p_j\Pi_{ij}$. With $p=(0.25,0.50,0.25)$: A 2.80, **B 3.60**, C 0.00. EMV is the best average
over repeatable situations, not a guarantee for one launch: B still loses 3 M if demand is low.

### 10.2 Uncertainty: five criteria

| Criterion | Rule | Choice |
|---|---|---|
| Wald (maximin) — pessimist | maximize the worst outcome (1.0 / −3.0 / −9.0) | A |
| Maximax — optimist | maximize the best outcome (3.4 / 7.4 / 11.0) | C |
| Savage (minimax regret) | regret $R_{ij}=\max_k\Pi_{kj}-\Pi_{ij}$; minimize the largest (7.6 / 4.0 / 10.0) | B |
| Hurwicz, $\alpha=0.6$ | $\alpha\max+(1-\alpha)\min$ (2.44 / 3.24 / 3.00) | B |
| Laplace | equal probabilities (2.60 / 3.13 / 0.33) | B |

$\alpha$ is the decision maker's **optimism**, not a probability. In the Hurwicz case, A wins for $\alpha<0.5$, B
for $0.5<\alpha<0.625$ and C above. **There is no single best criterion**: the criterion expresses the available
information and the attitude to risk.

### 10.3 The value of information and Bayes

- **Perfect information.** $EVwPI=\sum_j p_j\max_i\Pi_{ij}=5.50$, so $EVPI=5.50-3.60=\mathbf{1.90}$ M ₸. This is
  the most a perfect forecast is worth.
- **An imperfect forecast.** $P(+\mid\text{low, medium, high})=(0.1,0.4,0.8)$.
  - Bayes gives $P(+)=0.425$ and $P(\text{high}\mid+)=0.2/0.425=\mathbf{0.471}$, not 0.8, because "+" also
    occurs at lower demand.
  - After "+" the best choice is B; after "−" it is A.
  - $EVSI=3.82-3.60=0.22$ M ₸, which is at most EVPI.
- **Sensitivity.** With $P(\text{low})=0.25$ and $P(\text{high})=q$, $EMV(B)=3+2.4q\ge EMV(A)=2.8$ for every
  $q\ge0$. The choice between A and B is robust.

**Connection to Lecture 7.** EMV is a weighted sum like WSM, with probabilities as the weights and states of the
world instead of criteria. Laplace is the equal-weights case.

Detailed notes: [Lecture 8](lecture8/theory.md).

## 11. Lecture 9 — Intelligent DSS, multi-agent systems, optimization and Monte Carlo

### 11.1 From classical to intelligent DSS

An **intelligent DSS** adds to data, models and selection rules:
- knowledge (rules, ontologies, graphs);
- ML forecasts and adaptation;
- explanations;
- assistants and agents.

Its architecture is: data → preparation → ML / models → decision engine → recommendation, with a knowledge base
and a **human with explanations** around the chain. Intelligence extends support; it never removes verification.

**Prediction ≠ decision** (inventory case: on-hand $I=120$, forecast $D=180$, safety stock $SS=40$, receipts
$R=20$):
1. The rule $\text{IF }(I+R)<(D+SS)\text{ THEN order}$ fires, since $140<220$.
2. The replenishment amount is $Q=\max(0,D+SS-I-R)=80$.
3. A budget of 90 000 ₸ at 1 500 ₸ per unit allows only **60**.

The model predicts 180; the DSS recommends 60 and states the uncovered need of 20. A constraint changed the feasible
decision.

### 11.2 Explanation, human-in-the-loop, knowledge graphs and LLMs

- **Explanation tools.**
  - Global: feature importance, partial dependence.
  - Local: SHAP, LIME.

  An explanation of a model is **not proof of causation**.
- **Human-in-the-loop.** The system proposes, a specialist checks, the decision is approved and the result is
  recorded. Cases with a high cost of error, unusual situations or rule violations are **escalated to a human**.
- **Knowledge graphs** hold entities and typed relations (supplier → supplies → product).
- **LLM + RAG** can explain verified numbers with sources. Its risks are invented facts, misread numbers, data
  leaks and poor reproducibility. Mitigations are checked sources, structured tools, limited rights and HITL.

### 11.3 Multi-agent DSS

Specialized agents divide the work:
- data;
- forecast;
- rules;
- optimization;
- explanation;
- a coordinator.

An agent is not necessarily an LLM. Coordination can be centralized (controllable), decentralized (autonomous) or
hybrid. A conflict, such as "order 80" versus "the budget allows 60", is resolved by **optimization under
constraints with the compromise recorded**. Use agents only when the task really splits by competence; otherwise,
one model plus rules is enough.

### 11.4 Optimization

| Model | Variables | Use |
|---|---|---|
| LP | continuous, linear | resources, plans |
| IP | integer | purchases, equipment |
| MILP | mixed integer and continuous, linear | logistics, production |
| NLP | nonlinear functions | nonlinear dependencies |
| Multi-objective | several conflicting goals, e.g. $\max F=w_1P_{norm}-w_2R_{norm}$ | profit versus risk |

**Three-product purchasing (IP):**

$$
\max\ 400x_1+700x_2+1000x_3\quad\text{s.t.}\quad 1000x_1+1500x_2+2000x_3\le80\,000,\ \ x_1+2x_2+3x_3\le100,
$$

with demand bounds 40/30/20 and integer quantities.

**One optimum:** 25/30/5, with profit **36 000 ₸**. Both constraints are active. Buying only C, the highest-margin
product, is impossible within budget, space and demand.

**What-if (re-optimization):**

| Condition | Optimal plan | Profit |
|---|---|---:|
| Budget 70 000 | 0 / 20 / 20 | 34 000 |
| Budget 90 000 | 40 / 30 / 0 | 37 000 |
| Warehouse 90 | 40 / 25 / 0 | 33 500 |
| Warehouse 110 | 5 / 30 / 15 | 38 000 |

Sensitivity: +12.5 % budget gives +2.78 % profit, a coefficient of 0.222.

### 11.5 Scenarios and Monte Carlo

- **Scenario analysis** compares chosen futures. **What-if** changes a parameter and re-optimizes. **Monte Carlo**
  keeps the plan fixed and samples random inputs to get a **distribution** of results.
- **Setup.** Demand is triangular (minimum, mode, maximum). Sales are $\min(d,q)$, and unsold stock has no value.
- **Results** of 100 000 runs for the plan 25/30/5:
  - mean profit 29 853 ₸;
  - median 33 800 ₸;
  - 5th percentile 11 800 ₸;
  - P(loss) 0.01 %, P(shortage) 99.99 %, P(leftovers) 51.49 %.
- **What the results show.** The plan was optimal for **one** forecast; under uncertainty its expected profit is
  below the planned 36 000.
- **Comparing plans fairly.** Compare plans on the **same** simulated scenarios. A cautious plan can trade a
  slightly lower mean for a better 5th percentile.
- **The optimum is not unique.** Among 16 equally optimal plans, simulation picks a more robust one (30/20/10).
  One optimum is never enough.

**Integrated architecture:** data + ML → forecast distributions → optimization → candidate plans → simulation →
evaluation of profit, risk and constraints → human approval.

Detailed notes: [Lecture 9](lecture9/theory.md).

## 12. How to use the theory in each assignment

### Assignment 1 — Analyze the system's cognitive functions

**Core question:** which cognitive functions does the selected system actually demonstrate?

Use Lecture 1's ten functions as the organizing framework. For each, describe input, mechanism, output, evidence and limitations. Address the brief's nine analysis questions explicitly. Distinguish implemented behavior from proposals and undocumented assumptions.

A strong explanation is: “The system stores a preference and retrieves it to alter a later recommendation.” A weak explanation is: “It has memory because it uses AI.” If evidence only supports a partial capability, say so.

**Theory needed:** cognitive functions, function versus mechanism, model versus system, evidence-based capability analysis.

### Assignment 2 — Design an architecture that can perform those functions

**Core question:** how do the components cooperate, and what flows between them?

The brief identifies seven components: **input, perception, attention, memory, learning, decision-making and action**. Explain each component's function, data, technology and output. Draw an architecture with meaningful arrows and address the forty analysis questions. A table of technologies alone does not explain the system.

For a proposed learning module, state exactly what changes: neural parameters, a user profile, a rule threshold, or another state. If a feature is future work, label it that way. Separate live inputs from replayed or synthetic inputs.

**Theory needed:** Lecture 2 mechanisms and memory, Lecture 3 architecture/representation, Lecture 5 system boundaries and feedback.

### Assignment 3 — Implement and demonstrate cognitive components

**Core question:** can another person observe the functions working together?

Demonstrate **perception, attention, memory and knowledge representation**. The brief requires at least three knowledge entities, three rules, queries and at least three scenarios showing the six-step cycle. Provide source/notebook evidence, a report and the required 5–7-slide presentation.

For each scenario, show:

1. Input and context.
2. Perception output.
3. Attention selection and reasons.
4. Memory retrieved or updated.
5. Knowledge queries/rules and their results.
6. Final output/action and explanation.

Include contrasting cases. A memory demonstration should show what changes when relevant history is present. A rule demonstration should show its triggering facts. A perception demonstration should expose uncertainty or bad input rather than only successful labels.

In the supplied Ward prototype, explicit rules and feedback affect action scores; optional photo/speech models perform pretrained inference. Its existing `relevance + preference − risk penalty` score is distinct from Assignment 4's WSM/TOPSIS calculations. Walking barriers in that older engine apply a penalty; the standalone Assignment 4 demo uses explicit hard exclusions.

**Theory needed:** Lectures 2–3 mechanisms and representations; Lecture 4 limits of inference; Lecture 5 explanations and verification.

### Assignment 4 — Formalize the choice and implement multicriteria ranking

**Core question:** which feasible option best fits the declared criteria and preferences, and why?

**Task 4.1:** define the decision maker, objective, at least five alternatives, at least five criteria, units, directions, constraints, consequences, problem classification, DSS type, initial matrix and weights totaling 1.

**Task 4.2:** implement Python inputs and validation, show normalization separately, calculate WSM and TOPSIS including intermediates, rank alternatives, compare methods and explain differences. Provide at least two visualizations and a way to change weights and recalculate. Streamlit is the interface selected for this project.

The brief does not explicitly specify a separate Assignment 4 PDF report or slide deck. The formal description, working code, numerical outputs and visualizations must nevertheless be understandable and reproducible; the README and in-app explanation support that requirement.

**Theory needed:** Lecture 6 decision framework, the mathematical section above, Lecture 4 sensitivity/bias awareness and Lecture 5 faithful explanations.

### Assignment 5 — Football intelligence with cognitive technologies and a DSS

**Core question:** under a limited budget and incomplete data, which players (or investments) should a club consider, and why?

The brief asks for a team research project that uses cognitive technologies and a DSS partly or fully, ends in a
decision, and is good enough for a public GitHub repository and a CV. Our project,
[Moneyball AI](week5/moneyball-ai/README.md), has three parts:
- a historical study of player-value changes, with rank correlation 0.478 against 0.436 for an age baseline;
- a low-minutes risk model for transfers, with AUC 0.721 against 0.606 for prior minutes;
- a scouting dashboard for a Bologna central-midfield shortlist under a €10m fee cap.

The dashboard applies hard constraints first, then ranks with WSM or TOPSIS, compares the two and recomputes a 20 %
budget cut.

What to show:
- **evaluation on held-out seasons** against simple baselines;
- **leakage checks**: look-ahead removed before the final numbers;
- **honest limits**: market value is not sale price, and a score is not a probability that a transfer succeeds.

**Theory needed:**
- Lecture 7: constraints before ranking, dominance, operationalized criteria, weights, a budget-cut sensitivity test;
- Lecture 8: attitude to risk;
- Lecture 9: prediction ≠ decision, human verification;
- section 13: claims must match evidence.

### Final project — A cognitive system with a DSS element

**Core question:** can one system run the whole cognitive cycle on a real problem and let a person make an informed
final decision through a real DSS?

**Requirements:**
- the cycle **Perception → Attention → Memory → Reasoning → Decision-making → Action → Learning**, each function a
  separate module with a clear input and output that is visible in the interface (one LLM prompt imitating
  everything does not count);
- an interactive DSS with at least 3 alternatives, at least 3 criteria with user-changeable weights, an explicit
  model, a ranked recommendation, an explanation and what-if analysis, where the human makes the final choice;
- a PDF of at most 10 slides, a live Streamlit demo and a zip with code, README, requirements and test data;
- a defense of 5 minutes of talk, 2 minutes of demo and 3 minutes of questions;
- grading: A technical 40, B presentation 40, C interface 20.

**Our project, [Ward 2.0](final_exam/ward-final/README.md),** applies the whole course to post-meal glucose coaching
on real CGM data.

| Lecture | Where it appears in Ward 2.0 |
|---|---|
| 1 Cognitive functions | the seven functions as separate modules with typed inputs and outputs |
| 2 Perception, attention, memory, learning | sensor fusion and features; salience with Isolation Forest; SQLite memory; ridge model, Beta feedback, policy update |
| 3 Knowledge representation | a knowledge graph and 12 IF–THEN rules with forward chaining and a visible trace |
| 4 Reasoning and biases | safety rules first; a confidence gate; evidence from the person's own meals |
| 5 Explainability and oversight | contributions, runner-up comparison, "Method & why"; the human decides |
| 6 Decision problems and DSS | alternatives, criteria (benefit/cost), constraints; a model-driven DSS with knowledge-driven checks |
| 7 WSM, TOPSIS, AHP, sensitivity | min–max WSM, TOPSIS cross-check, AHP with CR, exact leader-change thresholds |
| 8 Risk and uncertainty | uncertainty made visible; robustness rather than a single number |
| 9 Intelligent DSS, Monte Carlo | prediction ≠ decision; Monte Carlo P(best); human-in-the-loop with escalation |

Full explanation: [Ward2_Final_Project_Explanation.pdf](final_exam/Ward2_Final_Project_Explanation.pdf).

## 13. Principles that apply to every assignment

### Make claims match evidence

| What you have | What you can reasonably claim |
|---|---|
| Diagram or description | Proposed architecture |
| Source code | Implemented mechanism visible in source |
| Saved output | Evidence of a recorded execution, with its conditions |
| Passing test | Checked behavior for that test's cases |
| Evaluation on appropriate held-out data | Performance under the stated evaluation setup |
| Borrowed benchmark or product statistic | A claim about that source/system, not your own result |

Tests do not prove correctness for every possible input. A successful demo does not establish clinical effectiveness, causality, fairness or general reliability.

### Keep these distinctions clear

- Saving information is not the same as retrieving and using it.
- Updating memory is not necessarily training a neural model.
- Pretrained inference is not fine-tuning.
- A graph path is not automatically a logical proof or causal relationship.
- A prediction is not a decision; one chosen action is not a multistep plan.
- A relevance score is not automatically a probability.
- A soft penalty is not a hard exclusion.
- A plausible explanation is not necessarily faithful to the computation.
- Synthetic assumptions are not measurements, even when the resulting calculations are exact.

### Explain a result so another person can reproduce it

State the input source, units, preprocessing, assumptions, algorithm, parameters and output. Identify what was calculated, what was supplied as an illustrative number, what was executed, and what remains proposed or unverified.

A useful defense of a result follows this sequence:

**“These were the inputs. These rules determined feasibility. This method transformed the inputs. These values produced the ranking. These assumptions could change the conclusion.”**

## 14. Short glossary

| Abbreviation | Meaning |
|---|---|
| AI | Artificial Intelligence |
| ML / DL | Machine Learning / Deep Learning |
| CNN / ViT | Convolutional Neural Network / Vision Transformer |
| NLP / ASR | Natural Language Processing / Automatic Speech Recognition |
| LLM | Large Language Model |
| RAG | Retrieval-Augmented Generation |
| KR / KG | Knowledge Representation / Knowledge Graph |
| RL | Reinforcement Learning |
| XAI | Explainable AI |
| DM / DSS | Decision Maker / Decision Support System |
| MCDM | Multicriteria Decision Making |
| WSM | Weighted Sum Model |
| TOPSIS | Technique for Order Preference by Similarity to Ideal Solution |
| WPM | Weighted Product Model |
| AHP / CR | Analytic Hierarchy Process / Consistency Ratio (accept if ≤ 0.10) |
| EMV | Expected Monetary Value |
| EVPI / EVSI | Expected Value of Perfect / Sample (imperfect) Information |
| LP / IP / MILP / NLP | Linear / Integer / Mixed-Integer Linear / Nonlinear Programming |
| MAS | Multi-Agent System |
| HITL | Human-in-the-Loop |
| SHAP / LIME | Local explanation methods for one model prediction |
| MC | Monte Carlo simulation |
| CGM | Continuous Glucose Monitor |

## 15. Can you explain the course without reading the slides?

Use these questions to check understanding:

1. **Why is a neural network not necessarily a cognitive system?** A model can perform one function; a system coordinates functions, information flows and behavior.
2. **What does perception add to raw input?** A task-useful representation, interpretation and potentially quality/uncertainty information.
3. **How does attention differ from memory?** Attention selects what matters now; memory retains and retrieves information across processing steps or interactions.
4. **How can behavior change without neural training?** Different context, retrieved history, stored preferences or explicit rules can change the output while parameters stay fixed.
5. **Why use a knowledge graph and rules?** The graph organizes named relationships; rules and queries use them to retrieve facts or derive specified conclusions.
6. **Why is abduction uncertain?** Several hypotheses can explain the same observation.
7. **What is automation bias?** Accepting machine output without adequate independent judgment or context checks.
8. **What makes an agent different from a single model response?** Coordinated observation, planning, tool/action execution and feedback toward a goal.
9. **Why does a prediction not determine an action?** Goals, feasible alternatives, preferences and consequences are still needed.
10. **Why filter constraints before ranking?** Otherwise attractive scores could compensate for an unacceptable option or distort normalization.
11. **Why normalize a decision matrix?** Criteria have different units and scales; the chosen transformation establishes how they can be compared.
12. **Why can WSM and TOPSIS disagree?** Their normalization and aggregation geometry differ, even with the same raw matrix and weights.
13. **Why test changed weights?** Sensitivity reveals whether a recommendation is stable or depends strongly on disputed preferences.
14. **What should a good explanation show?** The actual evidence, assumptions, rules/calculations, alternatives and limitations behind the result.
15. **What connects the assignments and the final project?** They progressively establish what the system does, how its components interact, whether they work, how its decisions are calculated and explained, how a DSS works on real data, and finally how the whole cycle runs in one system where a person makes the decision.
16. **Why can WSM and WPM rank differently?** WSM compensates a weak value with strong ones; WPM's product punishes a weak value much more.
17. **What does AHP's consistency ratio show, and what not?** It shows that pairwise judgments do not contradict each other (CR ≤ 0.10); it does not show that they are right.
18. **How do you find the weight at which the leader changes?** With the other weights kept in proportion, each WSM score is a line in that weight; the leader changes where two lines cross (Lecture 7: 40.16 %).
19. **What separates risk from uncertainty?** Under risk the probabilities of the states are known or can be estimated credibly; under uncertainty they are not.
20. **Why do EMV, Wald and maximax choose different strategies?** Each encodes a different attitude to risk: the best average, protection against the worst case, or a bet on the best case.
21. **What is EVPI, and why is EVSI smaller?** EVPI is the most a perfect forecast is worth; an imperfect forecast removes only part of the uncertainty, so it is worth less.
22. **Why is P(high demand | positive forecast) not 0.8?** The forecast is also positive in some low- and medium-demand cases; Bayes' rule weighs those by their prior probabilities (here 0.471).
23. **How does an intelligent DSS separate prediction from decision?** The forecast is one input; rules, constraints, costs and risks turn it into a recommendation that a human approves.
24. **Why simulate a plan that is already optimal?** It is optimal for one forecast; Monte Carlo shows its distribution of outcomes under uncertainty and can prefer a more robust plan.
25. **What makes the final project a cognitive system and not just a model?** Seven separate modules pass results to each other in one cycle; memory and learning change later decisions, and a DSS lets the person make the final choice.

For source-level detail, continue with the individual lecture notes. For assignment requirements, the original assignment brief remains authoritative.
