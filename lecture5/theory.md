# Lecture 5 — Modern Cognitive AI Systems

## Sources and coverage

- `Lecture_5.pptx`: all 27 slides, including image-only slides 3, 5, 8, 11, and 15. No additional speaker-note text or notebook is supplied.
- Root syllabus: Week 5 overview of modern cognitive technologies and human–AI interaction. The root PDF is a scanned syllabus, not a textbook.
- Neuro-symbolic AI and explainable AI (XAI) appear in the agenda, but the deck does not provide a detailed neuro-symbolic algorithm or named XAI-method tutorial. The bounded supplementary sections below explain those terms without pretending that missing slides exist.

## 1. Model versus cognitive system (slides 1–3)

A model typically maps an input to an output: image → CNN → class, or text → language model → response. A cognitive system coordinates multiple components around an ongoing task.

The image on slide 3 combines **perception → reasoning → planning → action**, supported by:

- Memory: history, experience, context.
- Knowledge: facts, rules, and databases.
- Tools: APIs, search, code, and external services.
- Feedback: action outcomes returned to later processing.

An architecture can therefore be cognitive without being one large neural model. Connecting components is necessary but not sufficient: the data flow must actually influence decisions and actions.

## 2. AI agents and their operating cycle (slides 4–9)

An **AI agent** receives information about an environment, selects actions directed toward a goal, and performs them autonomously or under human control.

Classical loop: environment → agent → action → environment. The LLM-agent diagram expands it to **observe → reason → plan → act → observe**, with repetition. Slide 9 emphasizes evaluation and replanning: **observe → plan → act → evaluate → replan**.

| Component | Role shown in the slide-8 architecture |
|---|---|
| Goal | Task, desired result, success criteria, constraints, preferences |
| LLM/reasoning model | Interprets the task and coordinates processing |
| Planning | Decomposes the goal, orders steps, and selects tools |
| Memory | Dialogue history, preferences, prior experience, short/long-term information |
| Tools | Search, APIs, databases, Python, calculators, external services |
| Environment | Internet, external systems, physical devices, and users |
| Feedback | Success/failure, new observations, outcome evaluation, plan corrections |

### Conference example

A model asked about next month's AI conferences can generate a response. An agent asked to find a suitable conference and prepare participation options can search, open source pages, extract dates, verify deadlines, compare relevance, save findings, and recommend options.

The distinction is observable tool use and task completion, not simply a longer answer. A claim to have searched is not evidence that a search happened.

### Research-paper example

Goal: identify three suitable papers from the preceding two years. Steps are search → check publication year → assess topic fit → compare → select. If fewer than three qualifying papers are found, evaluate the shortfall and search again. “Recent” must be defined relative to the task date rather than hard-coded indefinitely.

## 3. Agent memory and self-correction (slides 10–11)

| Memory | Meaning | Lecture example |
|---|---|---|
| Working | Current task constraints/context | Papers must be from 2025–2026 |
| Episodic | Prior interactions and outcomes | User previously selected a Transformer-based approach |
| Semantic | General facts, concepts, documents, knowledge bases | Topic definitions and research knowledge |

These categories describe informational roles. They can share a storage technology. The presence of an LLM context window does not itself establish persistent episodic memory.

The image on slide 11 shows **generate → evaluate → detect problem → revise**, then repeat. Its example detects only two papers when three were requested. This is computational self-evaluation, not evidence of consciousness.

Useful checks must be grounded in a criterion: count valid sources, verify dates, test code, or compare against constraints. A system can repeat its own mistaken assessment, so self-correction is a capability to evaluate rather than a guarantee.

## 4. Cognitive assistants (slides 12–16)

A **cognitive assistant** helps people carry out intellectual tasks using context, knowledge, memory, reasoning, and tools.

| Simplified chatbot | Cognitive assistant emphasis |
|---|---|
| Responds to an input | Helps complete a task |
| One exchange | Multiple coordinated steps |
| Limited active context | Uses relevant memory |
| Produces text | May operate tools |
| Reactive | May plan and revise |
| Delivers an answer | Delivers a task result with evidence |

These are teaching categories, not fixed product boundaries. A conversational interface can front a tool-using assistant.

The research-assistant example concerns AI-generated text detection. It interprets intent, develops a search strategy, finds papers, extracts information, checks sources, classifies methods, compares results, creates a table, and provides references. Comparisons require compatible datasets/metrics; a table of unrelated accuracy numbers does not automatically establish which method is best.

The capability image on slide 15 groups perception (text/image/audio/video), external knowledge, relevant-context memory, tools, multistep reasoning, planning, and actions around the assistant.

**Capability differs from reliability.** A system that succeeds once may still misread goals, hallucinate facts, misuse tools, or fail to detect its own errors. Evaluate repeated performance, including difficult and failure cases.

## 5. Neuro-symbolic AI and XAI: bounded supplements

### Neuro-symbolic AI

The agenda describes combining neural models, knowledge, and logical inference. A practical interpretation is:

**Neural perception → structured facts → symbolic rules/constraints → explained result.**

For example, a vision model produces a tentative object label and confidence; explicit rules decide whether the confidence is sufficient and whether the resulting action is allowed. A knowledge graph supplies relationships used in the explanation. Neural components handle learned representations; symbolic components make selected conditions explicit.

This does not imply that rules are automatically correct or that combining modules solves all reasoning problems. Incorrect perception can propagate into a perfectly executed rule. Ward's photo/speech models plus graph/rule engine provide a relevant architectural example, without requiring the claim that it implements every neuro-symbolic research technique.

### Explainable AI (XAI)

XAI means making a system's behavior understandable enough for the intended user to assess it. The supplied lecture develops this through evidence, alternatives, uncertainty, and consequences rather than a particular feature-attribution library.

For a rule system, show facts and fired rules. For a weighted ranking, show criterion values, normalized contributions, weights, exclusions, and sensitivity. A fluent generated justification is insufficient if it does not correspond to the calculation that actually produced the recommendation.

**Supplementary evaluation distinction:** an explanation can be understandable but unfaithful. Check both readability for the audience and fidelity to the actual decision process.

## 6. Roles, autonomy, and human oversight (slides 17–19)

| Role | Lecture example | Responsibility in the workflow |
|---|---|---|
| Tool | “Build a chart” | Human specifies and controls the operation |
| Assistant | “Analyze data and find anomalies” | AI supports intellectual work |
| Advisor | “Compare options and recommend a decision” | AI informs a choice |
| Agent | “Find information, choose tools, and complete the task” | AI coordinates actions toward a goal |

More autonomy increases the need to assess controls and consequences. The deck contrasts reversible email sorting, candidate recommendations affecting opportunities, and medical interventions with potentially serious consequences.

- **Human-in-the-loop:** the person participates in the decision before the consequential action.
- **Human-on-the-loop:** AI acts while a person monitors and can intervene.
- **Human-out-of-the-loop:** AI decides and acts without per-decision human participation.

These describe process arrangements. Nominal human review that merely rubber-stamps a score does not provide meaningful oversight; this connects to Lecture 4's automation bias.

## 7. From prediction to decision support (slides 20–25)

Cognitive capabilities become decision support when used to analyze alternatives, criteria, constraints, risks, consequences, and explanations.

Slide 21 gives a hypothetical **78% equipment-failure probability within seven days**. Candidate actions are:

| Alternative | Tradeoff in the lecture |
|---|---|
| Stop equipment now | High immediate cost; reduces exposure to operating failure |
| Continue with intensified monitoring | Lower interruption cost; residual failure risk |
| Schedule service in two days | Balances timing, cost, and risk |
| Redirect load elsewhere | Requires spare capacity/resources |

The 78% forecast does not determine the best option. Costs, consequences, intervention effects, available resources, and risk tolerance are also needed. No complete numerical decision matrix is supplied, so no defensible winner can be calculated from the deck alone.

A useful recommendation includes:

1. The proposed option.
2. Evidence and data sources.
3. An explanation tied to actual calculations/rules.
4. Other alternatives considered.
5. Uncertainty and limitations.
6. Expected consequences and tradeoffs.

The lecture's progression is information (“what happened?”) → forecast (“what may happen?”) → possible actions → decision support (“which option fits goals, criteria, constraints, and risks?”).

## 8. Hiring-agent case: all six discussion answers (slide 26)

The agent reads CVs, consults vacancies, compares skills, ranks candidates, explains results, and recommends three people. Candidate A has “92% match”; HR automatically invites only the highest-scoring three.

1. **Where can bias arise?** Historical hiring data, incomplete CV extraction, proxy features, subjective criteria/weights, language differences, and human over-trust in the ranking.
2. **Can 92% be trusted?** Only after understanding its definition, data quality, validation, and limitations. The displayed number alone is insufficient.
3. **What does 92% mean?** It might be a normalized matching score, similarity measure, or calibrated probability; the slide does not define it. Do not call it a 92% probability of job success.
4. **AI versus human decisions?** AI can extract information and present a ranked comparison; HR should assess requirements, omitted context, uncertainty, and final invitations through a defined review process.
5. **Required explanation?** Job criteria, supporting CV evidence, weights, missing information, contribution to the score, near alternatives, and limitations.
6. **Incorrect input data?** Errors can change scores and exclude qualified candidates. Correct the source data and recompute affected rankings; retain enough provenance to explain the change.

## 9. Code and supplementary revision questions

No executable source code or notebook accompanies this lecture. The following is **pseudocode**, not a runnable or tested agent implementation:

```text
observe the goal and constraints
repeat within a bounded task budget:
    plan the next useful step
    execute an allowed tool action
    observe the actual result
    verify evidence and task requirements
    if the result satisfies the requirements: return it
    revise the plan using the observed shortfall
return the partial evidence and the unresolved limitation
```

- **Does an agent need a neural model?** The general agent definition does not require one; the lecture focuses on modern LLM-based examples.
- **Does self-reflection prove consciousness?** No; it denotes an evaluation/correction process.
- **Does tool access prove success?** No; correct arguments, returned evidence, and outcome verification matter.
- **Why memory?** To preserve relevant constraints and use prior interactions in later steps.
- **Why is prediction insufficient?** Choice also depends on objectives, alternatives, constraints, and consequences.
- **Why explain rankings?** A user needs to understand the basis of the choice, especially when weights or inputs may be contested.

## 10. Revision summary and connections

Study the complete goal–planning–tools–environment–feedback loop, the three memory roles, capability versus reliability, and the three human oversight arrangements. The image-based architecture and self-correction diagrams are included in the explanations above. No source program or empirical benchmark is supplied in this folder.

Lectures 1–4 supply functions, mechanisms, representations, and reasoning risks. Lecture 5 combines them into systems. Lecture 6 formalizes choice. Assignment 4 should expose calculations and leave a clear human decision step; it does not need autonomous agents merely to rank alternatives.
