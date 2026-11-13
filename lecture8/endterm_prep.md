---
title: "Endterm preparation — Cognitive Technologies and Decision Support Systems"
subtitle: "Lectures 1–8: theory, the Weighted Sum Model (WSM), solved problems"
geometry: margin=2cm
fontsize: 10.5pt
mainfont: "Arial"
colorlinks: false
---

**What the endterm covers.** Theory from **Lectures 1 to 8**, and calculations **only with WSM** (professor's instruction). Part 1 is the theory, one section per lecture, each ending with the questions most likely to be asked and a worked case example with open questions and model answers. Part 2 is the WSM mathematics. Part 3 has solved WSM problems, Part 4 has practice problems with answers, Part 5 is a mixed theory self-test, and Part 6 is a one-page cheat sheet. Formulas from other lectures (CNN size, attention, cosine, EMV, TOPSIS, AHP) are given so you can explain them, but you are **not** expected to run long calculations with them.

**Course thread.** How can a computer turn observations into useful, explainable decisions, using knowledge, experience and human goals? Lectures 1–3 explain cognition, its mechanisms and its knowledge structures. Lecture 4 explains reasoning and its errors. Lecture 5 explains modern agents and assistants. Lectures 6–8 turn this into decision support: problem structure, multicriteria methods (WSM), and risk and uncertainty.

# Part 1. Theory by lecture

## Lecture 1. Introduction to cognitive technologies and systems

**Cognition** is the set of processes used to acquire, process, store and use information to understand an environment and guide behaviour: perception, attention, memory, learning, reasoning, decision-making, planning, communication. Thinking is one part of cognition, not a synonym for all of it.

| Term | Meaning | Example |
|---|---|---|
| System | Interconnected elements working toward a purpose | Email server, client, database, users |
| Technology | Methods and tools used to obtain a result | SMTP, IMAP protocols |
| Function | **What** a system can do | Store a message, recognise speech |
| Process | **How** actions unfold over time | Receive, filter, store, display |

**Three processing patterns.**

1. Traditional software: input → predefined algorithm → output.
2. Intelligent system: analyses data, learns patterns, classifies or predicts.
3. Cognitive system: perception → attention → memory → reasoning → decision → action → learning (and the outcome feeds back into learning).

The seven-stage sequence is a **teaching model**: real systems combine stages, use feedback and run parts in parallel. Machine learning alone does not give an integrated cognitive architecture.

**Foundations.** Six disciplines: psychology, neuroscience, artificial intelligence, linguistics, philosophy, computer science. **Cognitive technologies** model, support or implement cognitive functions: NLP, LLMs, computer vision, speech recognition, ML, knowledge representation, AI agents, multimodal AI. A **cognitive system** integrates several of them in one coordinated architecture.

| Property | Information system | Intelligent system | Cognitive system |
|---|---|---|---|
| Learning | Usually absent | Often present | Integrated with behaviour and adaptation |
| Reasoning | Limited | Possible | Important architectural role |
| Memory / context | Stored records | May be present | Used functionally in current behaviour |
| Decision maker | Usually the user | System and/or user | System working with the user |

These form a **continuum**, not strict classes. **Functional analogy:** AI "memory" is not human recollection, mathematical attention is not awareness, network weights are not a brain. Reproducing a function does not prove reproducing the human mechanism.

**The cognitive functions.**

| Function | Short definition | Key point |
|---|---|---|
| Perception | Acquire and interpret input (text, images, audio, sensors) | State the raw input **and** the representation produced |
| Attention | Select task-relevant information, suppress noise | Feature selection, ranking, neural attention |
| Memory | Working (current task), long-term (persistent knowledge), episodic (stored interactions) | Persistence **and** retrieval must both be shown |
| Knowledge representation | Rules, semantic networks, ontologies, knowledge graphs, embeddings, model parameters | See Lecture 3 |
| Learning | Offline (train before use), online (update in operation), context adaptation (change output from context without changing parameters) | Say **what changed**: weights, memory, policy or context |
| Reasoning | Derive conclusions: rule-based, logical, probabilistic, causal, LLM-based | See Lecture 4 |
| Decision-making | Select **what should be done** given goals, alternatives, constraints | A prediction alone does not choose an action |
| Planning | Build a sequence of actions toward a goal | One generated answer is not evidence of a planner |
| Communication | Interact with users, systems, APIs | Includes explanation and clarification |
| Self-evaluation | Check outputs, find errors, revise | "I checked" is not proof a check happened |

**Prediction vs decision vs action.** Prediction estimates a state of the world. Decision selects what to do. Action executes it. Example: 82% disease probability → recommend a test → schedule it. The probability alone does not specify the action.

**Cognitive profile.** Evaluate each function separately: function → implementation level → mechanism → evidence → limitation. A marketing label, a nice interface or the presence of an LLM is not evidence.

**Limitations of current AI:** unreliable reasoning, weak causal inference, limited persistent memory, dependence on training data, hallucinations, unreliable self-assessment.

**Classification examples:** calculator (arithmetic algorithm, no integrated architecture); spam filter (learned boundary, narrow scope); LLM chatbot (language and context; inspect memory, verification, planning, tools); autonomous agent (may integrate perception, planning, action, adaptation; evidence still required).

**Likely questions.** What is cognition? Define cognitive technology and cognitive system. Is ML sufficient for a cognitive system? (No: a classifier can stay a narrow perception-to-label component.) Memory vs learning? (Memory retains and retrieves; learning changes parameters, representations or policy.) Prediction vs decision? Is an LLM a cognitive system? (Depends on the whole architecture: persistent memory, action selection, planning, feedback.)

**Case example: "CampusBot", a university student assistant.** CampusBot answers students' questions about deadlines, remembers each student's earlier questions in the same session, and sends a reminder when a deadline is near. Its developers say "it is a cognitive system because it uses an LLM". The system also predicts that a student has a 70% chance of missing the next deadline and automatically emails the student's advisor.

**Open questions and answers.**

1. *Is CampusBot a cognitive system?* Not proven by the LLM alone. Build a cognitive profile function by function: perception (reads text), memory (session context only: working memory, no evidence of persistence), reasoning and planning (not shown), decision (reminder rule), action (reminder, email), learning (not shown). It shows several functions, but integration, persistent memory and feedback must be demonstrated.
2. *What is the difference between the 70% and the email to the advisor?* The 70% is a **prediction**; sending the email is a **decision and action**. The probability alone does not say who should act, whether contacting the advisor is appropriate, or what the student's context is (Lecture 4's automation bias).
3. *Does remembering earlier questions mean it learns?* Not necessarily. Memory stores and retrieves; learning changes parameters, a policy or behaviour. A session context is working memory; state **what changed** (weights, memory or context).
4. *How would you make it more clearly cognitive?* Add persistent (episodic) memory retrieved in later sessions, a feedback loop that evaluates whether reminders helped, and an explicit check before the email is sent.

## Lecture 2. Perception, attention, memory and learning

A **cognitive function** is a role; an **algorithm** is one implementation of it.

**Pipeline:** raw data → acquisition → preprocessing → feature/representation extraction → AI model → interpretation. Preprocessing removes irrelevant variation and puts inputs in the expected format (resize, crop, scale, normalise). A **feature representation** holds properties useful for the task; it is not the unchanged input.

| Modality | Raw input | Representation |
|---|---|---|
| Vision | Pixels | Feature maps, patches, detections |
| Text | Characters / tokens | Token IDs, contextual embeddings |
| Speech | Waveform | Acoustic features, transcript |
| User behaviour | Clicks, events | Preferences, counts, sequence embeddings |

Classifier rule: \(\hat y=\arg\max_y P(y\mid x)\) (the class with the highest probability).

**CNN.** Filters look at local neighbourhoods; each filter gives a **feature map**; stacked layers build edges → textures → shapes → parts → objects. Output size for dilation 1:

\[
H_{out}=\Big\lfloor\frac{H_{in}+2P-K}{S}\Big\rfloor+1
\]

(\(P\) padding, \(K\) kernel, \(S\) stride). Lecture example: \(224\to222\) with a \(3\times3\) kernel, stride 1, no padding; 16 filters give 16 maps, shape \([1,16,222,222]\). Pretrained ResNet18 first layer: kernel 7, stride 2, padding 3 gives \(224\to112\) with 64 maps. A random layer has **not learned** features.

**ViT (Vision Transformer):** split the image into patches, embed each patch, relate patches with attention. CNN emphasises local, hierarchical filtering; ViT uses attention among patch representations.

**Text:** text → tokenisation → token IDs → embeddings → contextual Transformer representations. An **embedding** is a numerical representation whose geometry captures learned features; individual coordinates usually do not map to a named concept. **Multimodal perception** combines input types (crack image + vibration + text log) into aligned representations.

**Cosine similarity** (retrieval):

\[
\cos(a,b)=\frac{a\cdot b}{\|a\|\,\|b\|}
\]

Range −1 to 1; 1 = same direction, 0 = orthogonal. Lecture example: query \([0.2,0.8,0.1]\) vs \([0.3,0.7,0.2]\) gives 0.978; vs \([0.9,0.1,0.4]\) gives 0.365, so the first document is retrieved.

**Attention.** Numeric encoding does not mean equal relevance. **Query Q** = what the position looks for; **Key K** = what is matched against; **Value V** = the information that is aggregated.

\[
A=\operatorname{softmax}\!\Big(\frac{QK^{T}}{\sqrt{d_k}}\Big),\qquad O=AV
\]

Steps: dot products \(QK^T\), divide by \(\sqrt{d_k}\), row-wise softmax (non-negative weights summing to 1), weighted sum of values. Lecture example: \(Q=[1,0]\), scores \([1,0.5,0]/\sqrt2\), weights \(\approx[0.456,0.320,0.225]\), output \(\approx[6.15,3.85]\).

- **Self-attention:** Q, K, V from the same sequence. **Cross-attention:** queries from one source, keys and values from another (a text question attending to image patches).
- **Multi-head:** several learned projections capture different relationships; heads need not have human-readable roles. Attention weights are not a full causal explanation, and attention is not awareness.

**Memory types.**

| Memory | Mechanism | Strength / limit |
|---|---|---|
| Parametric | Trained weights | Fast; individual facts hard to update, may be outdated |
| Contextual / working | Instructions, history, retrieved text in the context window | Directly usable; limited capacity |
| External | SQL / NoSQL, vector store, knowledge graph | Persistent; needs good retrieval |
| Episodic / application | Saved interactions and events | Continuity; only matters if retrieved and used |

Training seeks \(\theta^*=\arg\min_\theta L(\theta)\); context can change output **without** changing \(\theta\). A vector store does not replace exact SQL records. **RAG (retrieval-augmented generation):** query → retrieval → relevant documents → model context → answer, without retraining.

**Learning types.**

| Type | Signal and change |
|---|---|
| Supervised | Labelled pairs \((x,y)\) update parameters |
| Self-supervised | Targets derived from the data (next-token prediction) |
| Reinforcement (RL) | Reward from interaction trains a **policy**; state, action, reward, policy |
| Fine-tuning | More training of a pretrained model on selected data |
| In-context | Examples in the prompt change behaviour with no weight update |

**Continual learning** updates across ongoing tasks. **Catastrophic forgetting:** new-task updates degrade earlier abilities. Mitigation: replay old examples, regularise important weights, use separate parameters (reduces, does not eliminate).

**Glossary:** CNN, ViT, ASR (speech to text), NLP, KG (knowledge graph), ML, DL, RL, RAG, LLM, Policy (state → action), Planner, Classifier.

**Likely questions.** Pipeline of perception. Why preprocessing? What is a feature map and why many? CNN vs ViT. Explain Q, K, V and the attention formula; what does softmax do? Self vs cross attention. Four memory types; training vs context. How does cosine retrieval work? Name the learning signals. What is catastrophic forgetting and how is it reduced?

**Case example: a university FAQ assistant with retrieval (RAG).** A student asks "Can I retake the exam in the autumn?". The assistant converts the question to an embedding, retrieves the closest document by cosine similarity and answers from it. It returned the **2022** retake policy (cosine 0.97) instead of the current **2026** policy (cosine 0.93). The model itself was trained a year ago and was never updated.

**Open questions and answers.**

1. *Why did the old policy win?* Cosine similarity measures the direction of vectors, i.e. topical similarity, not truth, date or authority. The old document may simply use the same words. Fix: filter by date or version metadata and rerank.
2. *Which memory types are involved?* Parametric (model weights, outdated), contextual (the question and retrieved text in the context window), external (the document store with a vector index). Updating the **external** store fixes the policy without retraining.
3. *Why is RAG better here than fine-tuning?* The policy changes often; RAG updates facts by changing documents, with no retraining and with traceable sources. Fine-tuning changes weights, which is slow and makes individual facts hard to update.
4. *Explain Q, K, V in the model that reads the retrieved text.* The query asks what the current position needs, keys are matched to it, values are mixed by the softmax weights. Attention only selects among the text it was given; it cannot fix a wrong document.
5. *Name a risk of updating the model on new data.* Catastrophic forgetting: new updates can degrade earlier abilities; mitigate with replay, regularisation or separate parameters.

## Lecture 3. Knowledge representation and cognitive architectures

**Data** = recorded values (38.5, 120). **Information** = data with context (temperature 38.5 °C, heart rate 120 bpm). **Knowledge** = relationships, rules and concepts that support interpretation and decisions. Flow: raw data → information → knowledge → knowledge base → model → decision. **Knowledge representation (KR)** is the formal organisation of knowledge into structures a program can store, query and use.

**Eight approaches.**

| Approach | What it represents | Example | Trade-off |
|---|---|---|---|
| Logical models | Facts and formal relations | Student(Anna) | Precise inference; hard to formalise |
| Production rules | IF condition THEN conclusion | IF overheating AND vibration THEN high risk | Explainable; hard to maintain at scale |
| Semantic networks | Concepts linked by named relations | Dog —is-a→ Animal | Readable; inference semantics must be defined |
| Frames | Slots, values, defaults, inheritance | Person → Student → Anna | Convenient; defaults need care |
| Ontologies | Domain classes, properties, axioms | Student is-a Person; enrolledIn: Student → Course | Shared semantics; modelling complexity |
| Knowledge graphs | Entities and facts as triples | Anna —studies→ AI | Queryable paths; may be incomplete or wrong |
| Embeddings | Continuous vectors | Similar vectors for cat, dog | Similarity, not logical proof |
| Parametric (neural) | Patterns spread across weights | Trained model | Flexible; facts hard to inspect or update |

The first six are explicit structures; embeddings and parameters are distributed numerical representations. They can be combined in a hybrid architecture.

**Logic.** A **predicate** states a property or relation: Student(Anna) has one argument, Studies(Anna, AI) has two. First-order logic adds variables and quantifiers. Modus ponens pattern:

\[
P(a),\ \forall x\,(P(x)\to Q(x))\ \Rightarrow\ Q(a).
\]

Entailment test: \(KB\models q\) when \(KB\wedge\neg q\) is **unsatisfiable** (assuming KB is consistent). The notebook example is **propositional** (Boolean symbols), not full FOL.

**Production rules.** IF–THEN. Example: temperature > 90 → overheating; overheating AND high vibration → failure risk HIGH. A **rule trace** (fact → rule → derived fact → later rule) makes the result explainable. Used in expert systems and DSS. Weakness: maintenance, conflicts, exceptions.

**Semantic network:** nodes = concepts, edges = named relations (is-a, has, can). A path is connectivity; to infer inheritance, follow only **is-a** edges and define it as transitive. **Frame:** a typical entity as slots and values with defaults and inheritance. **Ontology:** formal specification of classes, properties and constraints of a domain (what kinds of things and relations are meaningful). **Knowledge graph:** facts as subject–predicate–object triples; ontology = vocabulary and schema, KG = concrete facts using it (they overlap in practice). Graph storage alone is not reasoning: queries, rules and interpretation must act on it.

**Embeddings vs parameters.** Embeddings represent inputs or entities; parameters define the transformations that produce and process representations. Both are numeric but not interchangeable.

**Cognitive architectures** organise perception, memory, knowledge, goals, reasoning and action into a working system. **SOAR** (State, Operator, And Result): behaviour as states, operator selection and resulting states. **ACT-R** (Adaptive Control of Thought—Rational): interacting modules modelling human cognition (J. R. Anderson, Carnegie Mellon). Modern AI architecture mapping:

| Function | Example mechanism |
|---|---|
| Perception | Language or vision model |
| Attention | Transformer attention |
| Working memory | Context window |
| Long-term memory | Vector database |
| Knowledge | Graphs, rules, embeddings |
| Retrieval | RAG |
| Reasoning | LLM plus symbolic methods |
| Action | Answer or tool call |
| Adaptation | Feedback-driven model or memory updates |

These are examples, not requirements: exact records may live in SQL and a deterministic rule engine may do the reasoning.

**Likely questions.** Data vs information vs knowledge. Name the eight representations and one trade-off each. Frame vs ontology; ontology vs knowledge graph. How do you test entailment? Rule trace vs graph path. Does a memory update mean neural learning? (No.) Why combine neural and symbolic methods? (Neural handles noisy input; rules and graphs give constrained, inspectable decisions.) SOAR and ACT-R.

**Case example: course-prerequisite knowledge base.** The registrar stores: Student(Anna); Completed(Anna, ML); the rule "Student(x) and Completed(x, ML) → CanStudy(x, DL)"; and "BachelorCourse and MasterCourse are subclasses of Course". A new rule is added: "if a student has a debt, then not CanStudy(x, DL)". Anna has a debt. The team also builds a graph where "Deep Learning —part of→ AI" and "AI —includes→ Machine Learning", and asks the graph whether ML is part of DL.

**Open questions and answers.**

1. *What follows for Anna and how do you test it?* Without the debt rule, CanStudy(Anna, DL) follows by modus ponens. Test: \(KB\wedge\neg q\) is unsatisfiable. With the debt rule the knowledge base becomes **inconsistent**, so every conclusion is "entailed"; the conflict must be resolved (priorities or exceptions).
2. *Which representations are used?* Logic (facts and rules), production rule (IF–THEN), ontology (class hierarchy), knowledge graph (triples). Rules are explainable through a rule trace; the graph is queryable.
3. *Can the graph answer "is ML part of DL?" from a path?* Not from a path alone. The relations have direction and meaning; the path goes AI → ML. Follow only edges whose relation supports the claim and define it as transitive; otherwise connectivity is misread as meaning.
4. *Ontology or knowledge graph?* The class hierarchy and property definitions (enrolledIn: Student → Course) are the ontology (schema); "Anna studies AI" is a fact in the knowledge graph.
5. *When would embeddings help instead of rules?* To find similar courses by meaning; but embeddings give similarity, not logical proof, so eligibility should stay in rules.

## Lecture 4. Cognitive reasoning, heuristics and biases

Flow: knowledge → reasoning → conclusion → evaluation → decision → action. A conclusion can be uncertain and still useful, but you must know what kind it is.

| Type | Direction | Example | Status of conclusion |
|---|---|---|---|
| Deduction | General rule + case → result | All mammals are warm-blooded; a whale is a mammal | **Guaranteed** if premises true and inference valid |
| Induction | Many cases → generalisation | Many white swans seen | Revisable; sampling matters |
| Abduction | Observation + candidate explanation → hypothesis | Wet road → maybe rain | Plausible, not guaranteed |
| Analogy | Relevant shared properties → transferred expectation | Similar batteries behave alike in cold | Depends on relevance of similarity |
| Causal | Cause → mechanism → effect | Cooling freezes water | Needs mechanism and conditions |

Deduction: \(\forall x\,(A(x)\to B(x)),\ A(a)\ \therefore\ B(a)\). **Valid** = correct form; **sound** = valid **and** true premises. Abduction: \(A\to B,\ B\ \therefore\ \text{possibly }A\); treating it as certain is the fallacy of **affirming the consequent**. A black swan breaks "all swans are white": "usually" and "always" differ.

**Correlation vs causation.** Association does not show that changing A changes B. Grades improving after a new system could be teaching changes, a different cohort or easier tests. Ward example: a lower glucose response after one meal does not prove recommending it will cause the same effect.

**Common sense:** unstated background knowledge about the physical and social world (ice cream in the sun melts). Hard for AI: unstated premises, ambiguity, exceptions, inconsistent use of learned patterns.

**Heuristic:** a simplified strategy giving a useful judgement with less effort ("a busy restaurant is good"). **Bounded rationality:** decisions under limited information, time and computation (ideal rationality assumes full comparison is possible). **Satisficing:** stop at the first option meeting acceptable thresholds (not a global optimum). **Fast thinking:** automatic and associative; **analytical thinking:** deliberate checks (27 × 43 = 1080 + 81 = 1161). Control question: *what evidence could overturn my first answer?*

**Heuristic vs bias:** a heuristic is a strategy; a **cognitive bias** is a systematic error pattern that can result from using it in the wrong situation.

| Bias | Human example | AI analogue | Check |
|---|---|---|---|
| Anchoring | First number shapes later judgement | Prompt assumes "server overload" | Compare independent hypotheses |
| Confirmation | Favour supporting evidence | "Prove X is better than Y" | Seek disconfirming evidence, common metrics |
| Availability | Easy to recall = seems frequent | Common error explanation dominates | Inspect real traceback and base rates |
| Framing | Presentation changes judgement | Advantages vs problems prompt | Neutral question, symmetric criteria |
| Loss aversion | Losses weigh more than gains | "Lose 10%" vs "retain 90%" | Show both frames |
| Overconfidence | Certainty beyond evidence | Fluent, invented citation | Verify the source |
| Status quo | Prefer the familiar | Always suggest a neural net for a small table | Compare simple baselines |
| Automation bias | Over-trust a machine | Human rubber-stamps an AI alert | Independent verification |

Anchoring numbers: laptop "500 000 → 350 000" looks 30% cheaper, but if market value is 330 000 it is about 6.06% **above** market. An LLM does not literally "feel" loss aversion: functional resemblance is not identical psychology.

**Cases.** *Fraud alert:* normal purchases up to 100 000 KZT in Kazakhstan; 850 000 KZT in Germany at 03:15 flagged and blocked; it was a real trip. Model side: missing context, class imbalance, threshold, anomaly score treated as calibrated probability. Human side: anchoring, confirmation, automation bias. Better flow: recommendation → context check → alternative explanations → human decision. An anomaly is a reason to **investigate**, not proof of fraud. *Academic risk 87%:* student was on an authorised competition trip. The failure belongs to the **whole process** (model lacked context, human accepted it unchecked). A score should trigger review, not a verdict.

**Reducing errors:** examine alternative explanations, use base rates, separate confidence from evidence; for AI check data quality, test equivalent prompt wordings, verify external facts; keep the final human step inspectable.

**Likely questions.** Compare the five reasoning types and say which is guaranteed. Valid vs sound. Why is abduction uncertain? Heuristic vs bias; bounded rationality; satisficing. Explain anchoring, confirmation bias and automation bias with a DSS example. Why is "87% risk" not a decision?

**Case example: sales fall after an app update.** A delivery company's orders dropped 12% in the month after a new app version. The analyst says: "the new interface is bad". The first number she saw was "−12%", and she only collects negative reviews. A chatbot asked "list problems of the new app" returns a long list. The manager says "last time an update failed too, so this one probably failed". Meanwhile a competitor started a discount campaign and it rained for weeks.

**Open questions and answers.**

1. *Which reasoning type is "the interface caused the drop"?* Abduction (best explanation of an observation): plausible, not guaranteed. Other causes (competitor, weather, season) can explain the same drop. Establishing causation needs a comparison, such as an A/B test or users who did not update.
2. *Which biases appear?* Anchoring (the −12% figure), confirmation bias (collecting only negative reviews), availability (remembering the last failed update), framing and automation bias (the chatbot answers a prompt that asked only for problems).
3. *Is the manager's argument "last time it failed" an analogy or induction?* It is an analogy from one similar case; its strength depends on whether the two updates are relevant in the aspects that matter.
4. *How would you improve the analysis?* Use base rates (normal monthly variation), compare matched groups, ask a neutral prompt "list advantages and problems", check data and look for evidence that could overturn the first answer.
5. *Is "heuristic" the same as "bias" here?* No. "Look at the newest change" is a heuristic that is often useful; it becomes a bias when it excludes other explanations.

## Lecture 5. Modern cognitive AI systems

**Model vs cognitive system.** A model maps input to output (image → CNN → class). A cognitive system coordinates components around an ongoing task: **perception → reasoning → planning → action**, supported by memory, knowledge, tools and feedback. Connecting components is necessary but not sufficient: data flow must actually change decisions.

**AI agent:** receives information about an environment, selects actions toward a goal, and performs them autonomously or under human control. Loop: **observe → reason → plan → act → evaluate → replan**.

| Component | Role |
|---|---|
| Goal | Task, desired result, success criteria, constraints |
| LLM / reasoning model | Interprets the task, coordinates |
| Planning | Decomposes the goal, orders steps, chooses tools |
| Memory | Dialogue history, preferences, experience |
| Tools | Search, APIs, databases, Python, calculators |
| Environment | Internet, systems, devices, users |
| Feedback | Success/failure, new observations, corrections |

Agent vs plain LLM: asked for conferences, an LLM can write an answer; an **agent** searches, opens pages, extracts dates, verifies deadlines, compares, saves and recommends. The difference is observable tool use and task completion, not a longer answer.

**Agent memory:** *working* (current constraints, e.g. papers from 2025–26), *episodic* (past interactions and outcomes), *semantic* (general facts and documents). **Self-correction loop:** generate → evaluate → detect problem → revise (found 2 papers, 3 requested, search again). It is computational evaluation, not consciousness, and must be grounded in a criterion (count sources, check dates, run tests); a system can repeat its own mistaken assessment.

**Cognitive assistant:** helps a person complete intellectual tasks using context, knowledge, memory, reasoning and tools. Compared with a simple chatbot it handles multiple coordinated steps, uses memory, operates tools, plans and revises, and delivers a task result with evidence. **Capability ≠ reliability:** succeeding once does not exclude hallucinations, wrong tool use or undetected errors; test repeated runs and failure cases.

**Neuro-symbolic AI:** neural perception → structured facts → symbolic rules and constraints → explained result. Wrong perception can still flow through a correctly executed rule. **XAI (explainable AI):** make behaviour understandable to the intended user: for rules show the facts and fired rules; for a weighted ranking show criterion values, contributions, weights, exclusions and sensitivity. An explanation can be understandable but **unfaithful** to the real computation; check both.

**Roles and autonomy.**

| Role | Example | Who does what |
|---|---|---|
| Tool | "Build a chart" | Human specifies and controls |
| Assistant | "Analyse data, find anomalies" | AI supports intellectual work |
| Advisor | "Compare options and recommend" | AI informs the choice |
| Agent | "Find information, choose tools, finish the task" | AI coordinates actions |

More autonomy requires more control. **Human-in-the-loop:** a person takes part in the decision **before** the action. **Human-on-the-loop:** AI acts, a person monitors and can intervene. **Human-out-of-the-loop:** AI decides and acts with no per-decision human. A person who only rubber-stamps a score is not meaningful oversight (automation bias).

**From prediction to decision support.** Flow: information (what happened?) → forecast (what may happen?) → possible actions → decision support (which option fits goals, criteria, constraints, risks?). Example: 78% chance of equipment failure in 7 days; options: stop now, intensify monitoring, service in 2 days, redirect load. The 78% **does not choose** the action; you also need costs, consequences, resources and risk tolerance. A good recommendation states: the option, evidence and sources, an explanation tied to the real calculation, alternatives considered, uncertainty and limits, expected consequences.

**Hiring agent (92% match).** Bias sources: historical data, CV extraction errors, proxy features, subjective weights, human over-trust. 92% is undefined (match score? similarity? calibrated probability?); it is not "92% chance of job success". Needed: criteria, evidence from the CV, weights, missing data, near alternatives, limits; wrong input must be corrected and the ranking recomputed.

**Likely questions.** Model vs cognitive system. Agent loop and components. Agent vs chatbot with an example. Three memory roles. Capability vs reliability. Tool vs assistant vs advisor vs agent. In/on/out of the loop. Why is a prediction not a decision? What must a good recommendation contain? What is XAI and what does "faithful" mean?

**Case example: a procurement agent.** A company deploys an AI agent that reads purchase requests, searches supplier sites, compares prices, places orders up to 500,000 KZT automatically and sends larger ones to a manager. In a test it succeeded 9 times out of 10. In the tenth case it ordered 200 laptops after reading "2 laptops" wrongly, and its self-check said "order verified" without opening the order system.

**Open questions and answers.**

1. *Why is this an agent and not just an LLM?* It observes (requests, websites), plans (search → compare → order), uses tools (browser, ordering API) and acts in an environment toward a goal; the loop is observe → reason → plan → act → evaluate → replan.
2. *Capability or reliability problem?* Reliability: success in 9 of 10 does not mean consistent success. Test repeated runs, including hard and failure cases.
3. *What is wrong with the self-check?* A model saying "verified" is not evidence. A grounded check compares the order with the request (quantity), or queries the order system.
4. *Which human-oversight arrangement is used?* Below 500,000 KZT, human-out-of-the-loop; above, human-in-the-loop (manager approves). Better: human-on-the-loop monitoring plus a quantity-sanity rule even for small orders; and avoid rubber-stamping.
5. *What must a recommendation to the manager contain?* The option, evidence (source pages), explanation tied to the real calculation, alternatives, uncertainty and consequences.
6. *Which memory would help?* Episodic memory of earlier orders and corrections (so a 200-laptop order looks unusual), working memory of the current constraints.

## Lecture 6. Decision problems and decision support systems

**Decision:** selecting an action from alternatives to reach an objective. **Decision process:** identify the problem, collect information, build alternatives, evaluate consequences, choose, implement, review. **Decision maker (DM):** the person or group with authority and responsibility for the choice (a model can recommend but is not accountable). **Individual** decision = one accountable chooser; **group** decision = several participants with different interests (voting, negotiation). The number of DMs and the number of criteria are independent.

**Seven elements of a decision problem:** objective, alternatives, criteria, constraints, consequences, decision maker, information. A scoring formula cannot repair an undefined objective or missing alternatives.

| Element | Meaning |
|---|---|
| Objective | What the decision should achieve |
| Alternative | A distinct, feasible course of action |
| Criterion | A measurable attribute; **benefit** (larger better) or **cost** (smaller better) |
| Constraint | A hard limit (budget, deadline, law); establish the feasible set **first**, then rank |
| Weight | Relative importance of a criterion **in a specific model** |

Several conflicting criteria in different units motivate **MCDM** (multicriteria decision making).

**Degrees of knowledge about consequences.**

| Situation | Knowledge | Response |
|---|---|---|
| Certainty | Outcomes known (under assumptions) | Compare or optimise |
| Risk | Outcomes **and probabilities** known | Expected value, reserves |
| Partial knowledge | Some forecasts, key behaviour unknown | Scenarios, flexible decisions |
| Deep uncertainty | No outcomes or credible probabilities | Experiments, learning, staged commitment |

Expected value: \(E[X]=\sum_s p_s x_s\). Example: probabilities 0.4, 0.4, 0.2 and profits 30, 10, −15 give \(0.4\cdot30+0.4\cdot10+0.2\cdot(-15)=13\) million: an average over the assumed distribution, not a promised result.

**Structuredness** is a different axis: **structured** (clear rules and procedure, payroll), **semi-structured** (model plus human judgement, credit score 0.27 plus a person), **unstructured** (no agreed procedure, strategy). Do not confuse structuredness with certainty.

**Decision cycle (Simon's model):** **Intelligence** (find and investigate the problem; not IQ), **Design** (construct alternatives, criteria, models), **Choice** (compare feasible options, select), **Implementation and feedback** (act, observe, revise). It is iterative. **Data is not a decision**: counts need interpretation, objectives, a model and an accountable choice.

**DSS (decision support system):** an interactive information system helping people with decision problems, combining data, models, knowledge and an interface while keeping the DM in charge.

| Subsystem | Content |
|---|---|
| Data | Internal (ERP, CRM, finance, sales), external (markets, weather, statistics, news) |
| Model | Statistics, optimisation, forecasting, ML, Monte Carlo simulation, MCDM |
| Knowledge | Expert rules, regulations, ontologies, experience |
| Interface | Dashboards, maps, explanations, natural-language interaction; must expose assumptions |

**Five DSS orientations** (dominant, not exclusive): **data-driven** (query, aggregate, drill down, OLAP/BI), **model-driven** (simulate, optimise: 100 trucks over 20 routes), **knowledge-driven** (explicit rules), **document-driven** (retrieve and interpret documents), **communication-driven** (group voting, discussion, consensus).

**History:** MIS 1960s–70s → DSS 1970s–80s → expert systems 1980s–90s → data warehouses / OLAP 1990s–2000s → BI 2000s–10s → big data / ML 2010s–20s → cognitive and generative systems 2020s. Periods overlap. Classic flow: database → model → report → human. Classical DSS can already give recommendations (optimisation, rules); that is not unique to generative AI.

**Four levels of analytics:** **descriptive** (what happened?), **diagnostic** (why?), **predictive** (what next?), **prescriptive** (what action?). Each adds assumptions; prediction alone does not pick the best action. Traffic example: 87% congestion in 30 minutes, then signal changes or rerouting recommended, a person accepts, modifies or rejects.

**DSS vs agent:** a DSS is usually invoked by a person to support their decision; an agent observes, plans and acts within delegated authority. Autonomous execution is a design choice, not proof of intelligence or safety.

**Failure sources:** **bad data** (stale income), **wrong model** (ignoring seasonality), **bias** (historical hiring), **hallucination** (an invented regulation in an explanation). Verify each separately. Reported historical cases (not independently verified):

| Case | Reported problem | Lesson |
|---|---|---|
| IBM Watson for Oncology | Trained on synthetic or unrepresentative cases; unsafe advice | Brand and expert input are not validation |
| Google Flu Trends | Search behaviour drifted; overestimated flu | A proxy can change its link to the target |
| Amazon recruiting | Male-dominated history penalised female-linked words | Historical labels can reproduce discrimination |
| COMPAS | Different false-positive rates reported across groups | Define cohorts, outcomes, thresholds, fairness metrics |
| Zillow Offers | Forecast error and exposure caused large losses | Model error plus operations can be costly |
| Knight Capital | Faulty deployment lost over $460 M in about 45 minutes | Deployment controls matter (not necessarily an ML failure) |

**University expansion case** (applications: AI 620, Data Science 470, Cybersecurity 590, Software Engineering 840): goal = sustainable expansion within resources; DM = university leadership; alternatives = each programme (phased, joint, postpone); criteria = student and graduate demand, readiness, staff, labs, cost, revenue, fit; constraints = budget, staff, lab capacity, accreditation. **Application counts are not enough** (no cost, conversion, outcomes or long-term demand), and Software Engineering's 840 does not prove it is best.

**Likely questions.** Define decision, DM, alternative, criterion, constraint. Certainty vs risk vs uncertainty. Structuredness vs certainty. Four stages of Simon's model. DSS architecture and five DSS types. Four analytics levels. DSS vs agent. Four sources of DSS failure with an example. Why is a high application count not a decision?

**Case example: a football club needs a striker.** A club has a budget of 20 million euros and must sign one striker in the summer window. The sporting director has five candidates and statistics, but no certainty about injuries or fit. The coach wants goals, the finance director wants a low fee, and the chairman wants a player who keeps his resale value. The club cannot exceed its wage budget.

**Open questions and answers.**

1. *Name the elements of the decision problem.* Objective (strengthen the attack within resources), alternatives (five candidates, perhaps "do not sign"), criteria (goals per 90 benefit; fee cost; age and resale value; injury risk cost), constraints (budget, wage cap), consequences (results, finances), decision maker (the sporting director/club leadership), information (statistics, scouting).
2. *Constraint or criterion: the fee?* The budget (20 million) is a **constraint**: any candidate above it is removed before ranking. "Prefer a lower fee" within the budget is a **criterion**.
3. *Certainty, risk or uncertainty?* Mostly risk or partial knowledge: injury chance can be estimated from history, fit in the new team is unknown. It is not certainty. If probabilities are not credible, scenarios are used.
4. *Structured, semi-structured or unstructured?* Semi-structured: a model ranks candidates, but human judgement (tactical fit, personality) is needed.
5. *Which stage of Simon's model is "collecting candidate statistics"?* Intelligence; building the candidate list and criteria is Design; ranking and selecting is Choice; signing and reviewing performance is Implementation and feedback.
6. *Which DSS type and analytics level?* Model-driven (multicriteria ranking) with data-driven input; descriptive (past stats), predictive (growth, risk), prescriptive (whom to sign).
7. *Why are goals scored alone not enough?* It ignores cost, age, risk, position fit and minutes played; data is not a decision.

## Lecture 7. Classical multicriteria DSS: WSM, TOPSIS, WPM, AHP

**Pipeline:** Normalization → WSM / TOPSIS → Ranking → Recommendation. Input: the value of each alternative on each criterion, the weight of each criterion, and the type of each criterion (benefit or cost). Running example: four suppliers with price (cost), quality (benefit), delivery time (cost), reliability (benefit). **Only WSM is calculated in the exam**; the other methods are defined here. The WSM mathematics is in Part 2.

**WSM (Weighted Sum Model):** normalise, multiply by weights, add; the largest total wins; it is **compensatory**. **TOPSIS:** choose the alternative closest to the **ideal** solution and farthest from the **worst**:

1. vector normalisation \(r_{ij}=x_{ij}/\sqrt{\sum_i x_{ij}^2}\) (directions kept);
2. weighting \(v_{ij}=w_jr_{ij}\);
3. ideal \(A^+\) (max benefit, min cost) and worst \(A^-\) (the opposite);
4. Euclidean distances \(d_i^+\) and \(d_i^-\);
5. closeness \(C_i=d_i^-/(d_i^++d_i^-)\), larger is better.

Supplier example: D 0.7100 > B 0.5834 > A 0.4397 > C 0.3384.

**WPM (weighted product model):** \(P_i=\prod_j r_{ij}^{w_j}\) (geometric aggregation, \(r_{ij}>0\)). It punishes a weak score more than WSM: scores 1 and 0.1 with weights 0.5 give WSM 0.55 but WPM 0.316. WPM assumes ratios of scores are meaningful.

**AHP (analytic hierarchy process, Saaty).** Hierarchy goal → criteria → alternatives; weights from **pairwise comparisons** on the Saaty scale (1 equal, 3 moderate, 5 strong, 7 very strong, 9 extreme, 2/4/6/8 intermediate). The comparison matrix is **reciprocal** (\(a_{ji}=1/a_{ij}\), diagonal 1); for \(n\) criteria only \(n(n-1)/2\) judgements are needed. Weights by row geometric mean \(g_i=\sqrt[n]{\prod_ja_{ij}}\), \(w_i=g_i/\sum g_k\). **Consistency:** \(CI=(\lambda_{max}-n)/(n-1)\), \(CR=CI/RI\); accept if **CR ≤ 0.10** (RI = 0.58 for n = 3, 0.90 for n = 4). A low CR shows internal consistency only, not that preferences are objectively right. Supplier example weights: price 0.1411, quality 0.4550, time 0.1411, reliability 0.2627, CR = 0.38%. Using these weights in WSM changes the winner from D to C.

**Alternatives.** A feasible, concrete option. Fair comparison needs: one task, comparable volume, same conditions, real availability, one evaluation date. **Constraints first, then ranking:** a supplier above the budget leaves the set; its quality does not compensate. Constraint ("delivery within 5 days") ≠ criterion ("prefer shorter delivery"). **Dominance:** \(a\) dominates \(b\) if \(a\) is no worse everywhere and strictly better somewhere.

**Criteria** must link to the goal, be clearly defined, measurable, have one direction, avoid **double counting** (reliability already including on-time delivery plus a delivery-time criterion), and be complete enough. **Operationalise** them: reliability = % of orders delivered complete and on time in the last 12 months.

**Weights:** equal (\(1/m\)); direct assignment (100 points); ranking; AHP (pairwise plus consistency check); **swing weighting** (value of moving a criterion from worst to best level, accounts for range); from data (reflects data, not preferences); group judgements (geometric mean in group AHP). A weight is meaningful only with its scale and normalisation.

**Sensitivity analysis:** vary one weight \(t\) and redistribute the rest, find the **threshold** where the leader changes (supplier example: reliability weight about **40.16%**, D leads below it, A above). Also vary input values, expert judgements, the normalisation method and the aggregation method. A **robust** decision survives reasonable changes; if a small change flips the leader, present several close options.

**Seven limits on interpreting results:**

1. First place is best only under the model's conditions.
2. A score is not a probability of success (TOPSIS 0.71 is not a 71% chance).
3. Numbers from different methods are not comparable.
4. A small gap is not always a real advantage.
5. A high total can hide an unacceptable value; exclude violators first.
6. The ranking depends on data quality and model design.
7. Changing the set of alternatives can change the ranking.

**Likely questions.** Steps of WSM and why normalise. Benefit vs cost. Why is WSM compensatory? Compare WSM, WPM and TOPSIS. Saaty scale; what is CR and the 0.10 rule? Constraint vs criterion; what is dominance? Ways to set weights; why swing weighting? What does sensitivity analysis show? Name the seven limits.

**Case example: choosing a cloud provider for the university (WSM).** Weights: cost 0.3, uptime 0.3, support response time 0.2, security score 0.2. Criteria types: cost and response time are costs; uptime and security are benefits.

| Provider | Cost, k KZT/month (cost) | Uptime, % (benefit) | Response, h (cost) | Security, pts (benefit) |
|---|---:|---:|---:|---:|
| P | 50 | 99.5 | 4 | 8 |
| Q | 70 | 99.9 | 2 | 9 |
| R | 40 | 99.0 | 8 | 6 |

**Open questions and answers.**

1. *Rank the providers with WSM (ratio normalization).* Extremes: min cost 40, max uptime 99.9, min response 2, max security 9. Scores: P \(0.3(0.8)+0.3(0.996)+0.2(0.5)+0.2(0.8889)=\mathbf{0.817}\); Q \(0.3(0.5714)+0.3(1)+0.2(1)+0.2(1)=\mathbf{0.871}\); R \(0.3(1)+0.3(0.991)+0.2(0.25)+0.2(0.6667)=\mathbf{0.781}\). Ranking: **Q > P > R.**
2. *The university requires uptime of at least 99.5%. What changes?* R violates the constraint and is removed **before** scoring. Recompute on {P, Q}: P \(=\mathbf{0.877}\) and Q \(=\mathbf{0.914}\) (P's cost ratio rises to 1.0). Q still wins, but the scores changed because the minima and maxima changed (limit 7).
3. *At what cost weight does P overtake Q?* Let the cost weight be \(t\), the rest keep proportions 0.3 : 0.2 : 0.2. \(S_P(t)=0.8237+0.1763t\), \(S_Q(t)=1-0.2857t\); equal at \(t^*\approx\mathbf{0.382}\). Below 38.2% Q leads; above, P leads. The current 0.3 is close to the threshold, so the choice is moderately sensitive.
4. *Is 0.914 a 91% chance that Q is the best choice?* No. It is a relative score within this set, with these weights and this normalization.
5. *Why is WSM compensatory here, and what would you do for a hard security minimum?* Q's strong uptime and response offset its high cost. If security of at least 8 is mandatory, make it a constraint (R is removed).
6. *What if the gap between two providers were 0.003?* A small gap is not a real advantage; run sensitivity analysis and present both.

## Lecture 8. Decision making under risk and uncertainty

**Three situations:** **certainty** (outcome known: maximise), **risk** (outcomes and probabilities known: expected values), **uncertainty** (outcomes without reliable probabilities: choice criteria that express attitude to risk). The deciding question: do we have credible probabilities?

**CampusAI case** (invented numbers): subscription price \(P=10\,000\) KZT/year, variable cost \(V=2\,000\) KZT; demand scenarios low 500, medium 1 500, high 3 000; strategies A pilot (capacity \(K=800\), fixed cost 3 M), B staged (1 800, 7 M), C full (3 500, 13 M). Profit:

\[
\Pi=(P-V)\cdot\min(D,K)-F
\]

**Payoff matrix** (M KZT): A = 1.0, 3.4, 3.4; B = −3.0, 5.0, 7.4; C = −9.0, −1.0, 11.0 (low, medium, high). No strategy dominates in every state.

| Criterion | Rule | Choice |
|---|---|---|
| **EMV** (risk) | \(EMV_i=\sum_jp_j\Pi_{ij}\); probabilities 0.25, 0.50, 0.25 give A 2.80, B 3.60, C 0.00 | **B** |
| **Wald (maximin)** | best of the worst: \(\arg\max_i\min_j\Pi_{ij}\) (pessimist) | **A** |
| **Maximax** | best of the best: \(\arg\max_i\max_j\Pi_{ij}\) (optimist, ignores losses) | **C** |
| **Savage (minimax regret)** | regret \(R_{ij}=\max_k\Pi_{kj}-\Pi_{ij}\); choose min of the max regret (A 7.6, B 4.0, C 10.0) | **B** |
| **Hurwicz** | \(H_i=\alpha\max_j\Pi_{ij}+(1-\alpha)\min_j\Pi_{ij}\); \(\alpha\) = optimism (not a probability); at \(\alpha=0.6\): A 2.44, B 3.24, C 3.00 | **B** |
| **Laplace** | equal probabilities \(L_i=\tfrac1n\sum_j\Pi_{ij}\): A 2.60, B 3.13, C 0.33 | **B** |

Hurwicz special cases: \(\alpha=0\) is Wald, \(\alpha=1\) is maximax. The answer changes with \(\alpha\) (A for small, B for middle, C for large). There is **no single best criterion**; the choice reflects available information and attitude to risk. EMV is an average over repeatable situations and does not guarantee profit in one launch.

**Value of information.** **EVPI** (expected value of perfect information) is the most one should pay to learn the scenario before deciding:

\[
EVwPI=\sum_jp_j\max_i\Pi_{ij},\qquad EVPI=EVwPI-\max_iEMV_i
\]

Here \(EVwPI=0.25\cdot1+0.5\cdot5+0.25\cdot11=5.5\) and \(EVPI=5.5-3.6=1.9\) M. Buying a perfect forecast pays only if it costs less than 1.9 M. **EVSI** (expected value of sample information) is the value of an imperfect forecast; \(EVSI\le EVPI\) (here 0.22 M).

**Bayes.** A forecasting system gives a "+" signal. \(P(+\mid\text{high})=0.8\) (the system's hit rate) is **not** the same as \(P(\text{high}\mid+)\) (what we need). Bayes' rule:

\[
P(S_j\mid+)=\frac{P(+\mid S_j)\,P(S_j)}{P(+)},\qquad P(+)=\sum_jP(+\mid S_j)P(S_j)
\]

With priors 0.25/0.50/0.25 and \(P(+\mid\cdot)=0.1/0.4/0.8\): \(P(+)=0.425\) and \(P(\text{high}\mid+)=0.471\), **not 0.8**. After "+" the best strategy is B; after "−" it is A.

**Sensitivity:** varying probabilities (EMV(B) = 3 + 2.4q, EMV(A) = 2.8 for \(P(low)=0.25\), \(P(high)=q\)) and price (8 000, 10 000, 12 000 KZT) shows how robust the choice is. **Before a real decision check:** inputs (conversion, willingness to pay, AI-query costs), the model (costs, capacity, stability of probabilities), consequences (maximum loss, budget, checkpoints, ability to stop).

**Link to WSM:** EMV is also a weighted sum, with scenario probabilities in place of criterion weights.

**Likely questions.** Risk vs uncertainty. Explain EMV, Wald, maximax, Savage, Hurwicz and Laplace in words and say what each assumes about the decision maker. What is α? What is EVPI and why is it an upper bound? Difference between \(P(+\mid\text{high})\) and \(P(\text{high}\mid+)\). Why can different criteria choose different strategies?

**Case example: sizing a student hackathon.** The organisers choose the hall size before knowing attendance. Profit in million KZT (rows: strategies, columns: low, medium, high attendance):

| Strategy | Low | Medium | High |
|---|---:|---:|---:|
| Small hall | 2 | 3 | 3 |
| Medium hall | −1 | 4 | 6 |
| Large hall | −5 | 1 | 9 |

Past years suggest probabilities 0.3, 0.5, 0.2, but the organisers are not sure they are reliable.

**Open questions and answers.**

1. *Risk or uncertainty?* Risk if the probabilities are credible; uncertainty if they are not. Both views are shown below.
2. *What does EMV choose?* \(EMV=\sum_jp_j\Pi_{ij}\): small 2.7, medium **2.9**, large 0.8 → **medium hall**. It maximises the average over repeated events; one event can still lose 1 million.
3. *What do Wald and maximax choose?* Wald (best of the worst: 2, −1, −5) → **small hall**; maximax (best of the best: 3, 6, 9) → **large hall**.
4. *What does Savage choose?* Best per state: 2, 4, 9. Maximum regrets: small 6, medium 3, large 7 → **medium hall**.
5. *Hurwicz with \(\alpha=0.4\)?* Small \(0.4(3)+0.6(2)=2.4\); medium \(0.4(6)+0.6(-1)=1.8\); large \(0.4(9)+0.6(-5)=0.6\) → **small hall**. \(\alpha\) is the organisers' optimism, not a probability.
6. *How much would a perfect attendance forecast be worth at most?* \(EVwPI=0.3(2)+0.5(4)+0.2(9)=4.4\); \(EVPI=4.4-2.9=\mathbf{1.5}\) million. Paying more than 1.5 million for a forecast is never worthwhile; an imperfect forecast (EVSI) is worth less.
7. *If a survey says "high attendance" and is right 80% of the time when attendance is high (but also says it 10% when low, 40% when medium), is P(high | survey) equal to 0.8?* No. By Bayes: \(P(+)=0.1(0.3)+0.4(0.5)+0.8(0.2)=0.39\); \(P(\text{high}\mid+)=0.16/0.39\approx\mathbf{0.41}\), not 0.8.
8. *Why do the criteria disagree?* They encode different attitudes to risk (pessimist, optimist, regret-averse, average); there is no single best criterion.

# Part 2. WSM mathematics

## 2.1 Notation

\(x_{ij}\) = raw value of alternative \(i\) on criterion \(j\); \(r_{ij}\) = normalised value; \(w_j\) = weight; \(S_i\) = WSM score; \(m\) = number of criteria.

## 2.2 Step 1 — Normalization (the one used in the lecture: ratio / linear-max)

\[
r_{ij}=\frac{x_{ij}}{\max_i x_{ij}}\quad\text{(benefit criterion)},\qquad
r_{ij}=\frac{\min_i x_{ij}}{x_{ij}}\quad\text{(cost criterion)}.
\]

The best value of every criterion becomes **1**; every other value is its proportion of the best. Costs are **inverted** (minimum over \(x\)), so that larger is better. Requirement: for costs, \(x_{ij}>0\).

**Alternative: min–max normalization** (used in Assignment 4), with the best value → 1 and the worst → 0:

\[
r_{ij}=\frac{x_{ij}-\min_i x_{ij}}{\max_i x_{ij}-\min_i x_{ij}}\ \text{(benefit)},\qquad
r_{ij}=\frac{\max_i x_{ij}-x_{ij}}{\max_i x_{ij}-\min_i x_{ij}}\ \text{(cost)}.
\]

> **Exam rule:** use the normalization the question names. If it names none, use the **lecture's ratio normalization**, and state that you did. Different normalizations can give different winners (Problem 4).

## 2.3 Step 2 — Weighted sum

\[
\boxed{S_i=\sum_{j=1}^{m}w_j\,r_{ij}}\qquad\text{with }\sum_j w_j=1.
\]

## 2.4 Step 3 — Ranking

Sort by \(S_i\) in descending order. The largest \(S_i\) is first.

## 2.5 The algorithm in six lines

1. Remove alternatives that **violate a hard constraint**.
2. Mark each criterion **benefit** or **cost**.
3. Normalise each column (ratio: \(x/\max\) for benefit, \(\min/x\) for cost).
4. Check \(\sum w_j=1\); if weights are given as points, divide by the total.
5. Compute \(S_i=\sum_jw_jr_{ij}\) for every alternative.
6. Rank; state the winner **with the assumptions**.

## 2.6 Worked example (the lecture's four suppliers)

| Supplier | Price ↓ | Quality ↑ | Delivery time ↓ | Reliability ↑ |
|---|---:|---:|---:|---:|
| A | 100 | 8 | 5 | 9 |
| B | 90 | 7 | 4 | 8 |
| C | 110 | 9 | 6 | 9 |
| D | 95 | 8 | 3 | 7 |
| Weight | 0.25 | 0.25 | 0.25 | 0.25 |

**Step 1.** Column extremes: min price = 90, max quality = 9, min time = 3, max reliability = 9. Supplier A:

\[
r_{\text{price}}=\frac{90}{100}=0.9000,\ \ r_{\text{quality}}=\frac{8}{9}=0.8889,\ \ r_{\text{time}}=\frac{3}{5}=0.6000,\ \ r_{\text{rel}}=\frac{9}{9}=1.
\]

| Supplier | Price | Quality | Time | Reliability |
|---|---:|---:|---:|---:|
| A | 0.9000 | 0.8889 | 0.6000 | 1.0000 |
| B | 1.0000 | 0.7778 | 0.7500 | 0.8889 |
| C | 0.8182 | 1.0000 | 0.5000 | 1.0000 |
| D | 0.9474 | 0.8889 | 1.0000 | 0.7778 |

**Step 2.** Equal weights, so each score is a quarter of its row sum:

\[
S_A=0.25(0.9000+0.8889+0.6000+1)=0.8472,\qquad S_D=0.25(0.9474+0.8889+1+0.7778)=0.9035.
\]

| Place | Supplier | \(S\) |
|---:|---|---:|
| 1 | D | 0.9035 |
| 2 | B | 0.8542 |
| 3 | A | 0.8472 |
| 4 | C | 0.8295 |

**Answer:** with equal weights and ratio normalization, supplier **D** ranks first. D wins despite the lowest reliability because it has the shortest delivery time and a low price (compensation).

## 2.7 Unequal weights change the winner

Suppose the weights are price 0.1411, quality 0.4550, time 0.1411, reliability 0.2627 (these come from an AHP matrix in the lecture). With the same normalised table:

\[
S_C=0.1411(0.8182)+0.4550(1)+0.1411(0.5)+0.2627(1)=0.9038,
\]

and D = 0.8836, A = 0.8789, B = 0.8344. **The winner changes from D to C**, because quality now carries about 45.5% of the weight. Lesson: the winner depends on the weights.

## 2.8 Sensitivity: finding the weight at which the leader changes

Let one criterion have weight \(t\) and share the rest **proportionally** (or equally) among the others. Every score is then **linear in \(t\)**:

\[
S_i(t)=a_i+b_i\,t .
\]

Two alternatives \(p,q\) tie when \(a_p+b_pt=a_q+b_qt\):

\[
\boxed{t^*=\frac{a_q-a_p}{b_p-b_q}} .
\]

Lecture example: reliability has weight \(t\), the other three share \(1-t\) equally, \(w=\frac{1-t}{3}\):

\[
S_A(t)=\frac{1-t}{3}(0.9+0.8889+0.6)+t\cdot1\approx0.7963+0.2037\,t,
\]
\[
S_D(t)=\frac{1-t}{3}\Big(\tfrac{18}{19}+\tfrac89+1\Big)+\tfrac79\,t\approx0.9454-0.1676\,t .
\]

\[
t^*=\frac{0.9454-0.7963}{0.2037+0.1676}\approx0.4016 .
\]

Below about **40.16%** D leads; above it A leads. Check by substitution: at \(t=0.55\), \(S_A=0.9083\) and \(S_D=0.8532\). The threshold holds only for WSM, this normalization and this rule for redistributing the other weights.

**Quick way to compute** \(a_i\) and \(b_i\): \(a_i\) is the score at \(t=0\) (the other criteria share all the weight), and \(a_i+b_i\) is the score at \(t=1\) (only criterion \(j\) counts). So \(b_i=S_i(1)-S_i(0)\).

## 2.9 Common mistakes

- Using the formula for the wrong type: for a **cost** criterion it is \(\min/x\), never \(x/\max\).
- Forgetting that normalization is computed from the **current set**; after removing or adding an alternative, recompute the maxima and minima.
- Weights that do not sum to 1 (points must be divided by their total).
- Ranking a constraint violator because its score is high.
- Saying "the score is the probability of success" or "X is simply the best" without the model's conditions.
- Mixing min–max and ratio within one table.

# Part 3. Solved problems

All of these use ratio normalization unless the problem says otherwise. Numbers were recomputed with code.

## Problem 1 — basic WSM with unequal weights

Three laptops are compared. Weights: price 0.4, battery 0.2, weight 0.1, performance 0.3.

| Laptop | Price, k KZT ↓ | Battery, h ↑ | Weight, kg ↓ | Performance, pts ↑ |
|---|---:|---:|---:|---:|
| X | 400 | 10 | 1.4 | 7 |
| Y | 500 | 12 | 1.2 | 9 |
| Z | 450 | 8 | 1.8 | 8 |

**Solution.** Extremes: min price 400, max battery 12, min weight 1.2, max performance 9.

| Laptop | Price | Battery | Weight | Performance |
|---|---:|---:|---:|---:|
| X | 400/400 = 1.0000 | 10/12 = 0.8333 | 1.2/1.4 = 0.8571 | 7/9 = 0.7778 |
| Y | 400/500 = 0.8000 | 1.0000 | 1.0000 | 1.0000 |
| Z | 400/450 = 0.8889 | 8/12 = 0.6667 | 1.2/1.8 = 0.6667 | 8/9 = 0.8889 |

\[
\begin{aligned}
S_X&=0.4(1)+0.2(0.8333)+0.1(0.8571)+0.3(0.7778)\\&=0.4+0.1667+0.0857+0.2333=0.8857\\
S_Y&=0.4(0.8)+0.2(1)+0.1(1)+0.3(1)\\&=0.32+0.2+0.1+0.3=0.9200\\
S_Z&=0.4(0.8889)+0.2(0.6667)+0.1(0.6667)+0.3(0.8889)\\&=0.3556+0.1333+0.0667+0.2667=0.8222
\end{aligned}
\]

**Ranking: Y (0.920) > X (0.886) > Z (0.822).** Y wins although it is the most expensive, because it is best on three criteria (compensation).

\newpage

## Problem 2 — weights given as points (football)

A club compares four midfielders. The sporting director gives points: fee 35, goals + assists per 90 minutes 30, pass accuracy 15, low-minutes risk 20 (total 100).

| Player | Fee, €M ↓ | G+A per 90 ↑ | Pass acc., % ↑ | Risk, % ↓ |
|---|---:|---:|---:|---:|
| A | 6 | 0.45 | 84 | 40 |
| B | 3 | 0.30 | 78 | 55 |
| C | 9 | 0.60 | 88 | 35 |
| D | 5 | 0.38 | 80 | 25 |

**Solution.** Weights: 0.35, 0.30, 0.15, 0.20 (points ÷ 100). Extremes: min fee 3, max G+A 0.60, max pass 88, min risk 25.

| Player | Fee | G+A | Pass | Risk |
|---|---:|---:|---:|---:|
| A | 3/6 = 0.5000 | 0.45/0.60 = 0.7500 | 84/88 = 0.9545 | 25/40 = 0.6250 |
| B | 1.0000 | 0.5000 | 0.8864 | 0.4545 |
| C | 0.3333 | 1.0000 | 1.0000 | 0.7143 |
| D | 0.6000 | 0.6333 | 0.9091 | 1.0000 |

Example, player D: \(0.35(0.6)+0.30(0.6333)+0.15(0.9091)+0.20(1)=0.2100+0.1900+0.1364+0.2000=0.7364\).

| Place | Player | \(S\) |
|---:|---|---:|
| 1 | D | 0.7364 |
| 2 | B | 0.7239 |
| 3 | C | 0.7095 |
| 4 | A | 0.6682 |

**Answer:** D. Interpretation: D is not the best on output (C is), but its low risk and moderate fee give the best compromise. The gap D–B is only 0.0125, so the choice is sensitive to the weights.

## Problem 3 — constraint first, then rank

Same table as Problem 2. The budget is **at most €8M per player**. Rank the feasible players.

**Solution.** Player C costs 9 > 8, so **C is removed before scoring**. The remaining set is A, B, D, so the extremes change: min fee 3, max G+A **0.45**, max pass **84**, min risk 25.

| Player | Fee | G+A | Pass | Risk | \(S\) |
|---|---:|---:|---:|---:|---:|
| A | 0.5000 | 1.0000 | 1.0000 | 0.6250 | **0.7500** |
| B | 1.0000 | 0.6667 | 0.9286 | 0.4545 | **0.7802** |
| D | 0.6000 | 0.8444 | 0.9524 | 1.0000 | **0.8062** |

Sums: \(S_A=0.1750+0.3000+0.1500+0.1250\); \(S_B=0.3500+0.2000+0.1393+0.0909\); \(S_D=0.2100+0.2533+0.1429+0.2000\).

**Ranking: D (0.806) > B (0.780) > A (0.750).** The winner is the same, but **all scores changed** (D 0.736 → 0.806) because the maxima and minima were recomputed on the new set. Never reuse old normalised values after removing an alternative (limit 7).

## Problem 4 — the normalization changes the winner

Three options, weights 0.4, 0.3, 0.3:

| Option | Cost ↓ | Quality ↑ | Speed ↑ |
|---|---:|---:|---:|
| A | 2 | 4 | 6 |
| B | 5 | 7 | 4 |
| C | 6 | 7 | 9 |

**(a) Ratio normalization.** min cost 2, max quality 7, max speed 9.

| Option | Cost | Quality | Speed | \(S\) |
|---|---:|---:|---:|---:|
| A | 2/2 = 1.0000 | 4/7 = 0.5714 | 6/9 = 0.6667 | **0.7714** |
| B | 2/5 = 0.4000 | 1.0000 | 4/9 = 0.4444 | **0.5933** |
| C | 2/6 = 0.3333 | 1.0000 | 1.0000 | **0.7333** |

Sums: \(S_A=0.4000+0.1714+0.2000\); \(S_B=0.1600+0.3000+0.1333\); \(S_C=0.1333+0.3000+0.3000\).

Ranking: **A > C > B.**

**(b) Min–max normalization.** cost range 2–6, quality 4–7, speed 4–9.

| Option | Cost | Quality | Speed | \(S\) |
|---|---:|---:|---:|---:|
| A | (6−2)/4 = 1.0000 | (4−4)/3 = 0.0000 | (6−4)/5 = 0.4000 | **0.5200** |
| B | (6−5)/4 = 0.2500 | 1.0000 | 0.0000 | **0.4000** |
| C | 0.0000 | 1.0000 | 1.0000 | **0.6000** |

Sums: \(S_A=0.4000+0+0.1200\); \(S_B=0.1000+0.3000+0\); \(S_C=0+0.3000+0.3000\).

Ranking: **C > A > B.**

**Answer:** under ratio normalization A wins; under min–max C wins. The two methods encode different assumptions: ratio compares *proportions of the best value*, min–max compares *position inside the observed range* (the worst value becomes 0, however good it is in absolute terms). This is why we must state the normalization with the result.

## Problem 5 — sensitivity: at what weight does the leader change?

Use the laptops of Problem 1. Let the **price weight be \(t\)** and the other three weights keep their proportions 0.2 : 0.1 : 0.3, so they share \(1-t\) as \(\tfrac13(1-t),\ \tfrac16(1-t),\ \tfrac12(1-t)\). At what \(t\) does X overtake Y?

**Solution.** Use the normalised table from Problem 1.

At \(t=0\) (the other three criteria share all the weight):
\[
S_X(0)=\tfrac13(0.8333)+\tfrac16(0.8571)+\tfrac12(0.7778)=0.2778+0.1429+0.3889=0.8095,
\]
\[
S_Y(0)=\tfrac13+\tfrac16+\tfrac12=1.0000 .
\]
At \(t=1\) only price counts: \(S_X(1)=1.0000\), \(S_Y(1)=0.8000\).

So \(S_X(t)=0.8095+0.1905\,t\) and \(S_Y(t)=1-0.2\,t\). Set them equal:

\[
0.8095+0.1905t=1-0.2t\ \Rightarrow\ t^*=\frac{0.1905}{0.3905}\approx0.488 .
\]

**Answer:** Y leads while the price weight is below about **48.8%**; above it X leads. Check at \(t=0.4\): \(S_X=0.8857\), \(S_Y=0.9200\) (Y leads, matches Problem 1). At \(t=0.6\): \(S_X=0.9238\), \(S_Y=0.8800\) (X leads). Interpretation: the current weight 0.4 is not far from the threshold, so the decision is moderately sensitive to how much the client cares about price.

\newpage

## Problem 6 — adding an alternative reverses the order of two others

Two options, weights 0.5 and 0.5:

| Option | Cost ↓ | Quality ↑ |
|---|---:|---:|
| A | 10 | 6 |
| B | 12 | 9 |

**Before.** min cost 10, max quality 9. A: \(0.5(1)+0.5(6/9)=0.8333\). B: \(0.5(10/12)+0.5(1)=0.9167\). Ranking: **B > A**.

**Add option C: cost 30, quality 20.** Now min cost is still 10 but max quality is 20.

| Option | Cost | Quality | \(S\) |
|---|---:|---:|---:|
| A | 10/10 = 1.0000 | 6/20 = 0.3000 | **0.6500** |
| B | 10/12 = 0.8333 | 9/20 = 0.4500 | **0.6417** |
| C | 10/30 = 0.3333 | 1.0000 | **0.6667** |

Sums: \(S_A=0.5(1)+0.5(0.3)\); \(S_B=0.5(0.8333)+0.5(0.45)\); \(S_C=0.5(0.3333)+0.5(1)\).

New ranking: **C > A > B**. The order of A and B has **reversed** although neither changed. Cause: C raised the maximum quality, so the quality scores of A and B both fell, and B (whose strength was quality) lost more. This is limit 7: a change in the set of alternatives can change the ranking, so always recompute.

## Problem 7 — dominance and constraint in one task

Five suppliers: price (€) ↓, quality (points) ↑, delay (days) ↓. Weights 0.4, 0.4, 0.2. Mandatory: **price ≤ 90**.

| Supplier | Price | Quality | Delay |
|---|---:|---:|---:|
| A | 80 | 7 | 5 |
| B | 85 | 8 | 4 |
| C | 95 | 9 | 3 |
| D | 90 | 7 | 6 |
| E | 70 | 6 | 7 |

**Solution.**

1. *Constraint:* C costs 95 > 90, so **C is out**, even though it has the best quality and delay.
2. *Dominance:* D (90, 7, 6) is dominated by A (80, 7, 5): A is cheaper, equal in quality, faster. B also dominates D. **D is dropped.**
3. *Remaining set:* A, B, E. Extremes: min price 70, max quality 8, min delay 4.

| Supplier | Price | Quality | Delay | \(S\) |
|---|---:|---:|---:|---:|
| A | 70/80 = 0.8750 | 7/8 = 0.8750 | 4/5 = 0.8000 | **0.8600** |
| B | 70/85 = 0.8235 | 1.0000 | 1.0000 | **0.9294** |
| E | 1.0000 | 6/8 = 0.7500 | 4/7 = 0.5714 | **0.8143** |

Sums: \(S_A=0.3500+0.3500+0.1600\); \(S_B=0.3294+0.4000+0.2000\); \(S_E=0.4000+0.3000+0.1143\).

**Answer: B (0.929) > A (0.860) > E (0.814).** Dropping the dominated D does not change the winner here, but it removes an option that could never be rationally chosen.

## Problem 8 — short theory answers

**(a) Why can a supplier with the worst reliability win under WSM?** WSM is compensatory: strong scores on other criteria, weighted, can offset one weak criterion. If a minimum reliability is mandatory, make it a **constraint** and remove the supplier first.

**(b) Is a WSM score of 0.92 a 92% chance of success?** No. It is a relative preference score inside this set of alternatives, with these weights and this normalization. It says nothing about the probability of a good outcome.

**(c) Two alternatives score 0.874 and 0.871. Is the first clearly better?** Not necessarily. The gap is smaller than the typical imprecision of expert scores. Run a sensitivity analysis, and if the leader flips with small changes, present both.

**(d) Why must \(\sum w_j=1\)?** So the scores stay on the 0–1 scale of the normalised values and different weight sets are comparable; with points, divide by the total.

**(e) Difference between a constraint and a criterion?** A constraint is a yes/no requirement applied **before** ranking and cannot be compensated. A criterion is a property to be traded off during ranking.

**(f) What does a "robust" decision mean?** The leader stays the same across a reasonable range of weights, values and methods.

# Part 4. Practice problems (answers at the end)

**Q1.** Three phones. Weights: price 0.5, camera 0.3, battery 0.2. Use ratio normalization. Rank them.

| Phone | Price, k KZT ↓ | Camera, pts ↑ | Battery, mAh ↑ |
|---|---:|---:|---:|
| P1 | 200 | 8 | 3000 |
| P2 | 250 | 9 | 4000 |
| P3 | 300 | 10 | 3500 |

**Q2.** Three strikers: fee (€M) ↓, goals per 90 ↑, age ↓ (younger is better for resale). Weights 0.4, 0.4, 0.2. Rank with **(a) min–max** and **(b) ratio** normalization. Does the winner change?

| Striker | Fee | Goals/90 | Age |
|---|---:|---:|---:|
| S1 | 10 | 0.7 | 24 |
| S2 | 6 | 0.5 | 29 |
| S3 | 8 | 0.6 | 26 |

**Q3.** Five suppliers A–E from Problem 7 with a **new rule**: mandatory price ≤ 85 and weights 0.5, 0.3, 0.2. Which are feasible, which are dominated, and who wins? *(Do it yourself with the Problem 7 table.)*

**Q4.** In Q1, let the **camera weight** be \(t\) and keep the price : battery proportion 0.5 : 0.2 for the rest. Find the \(t\) at which P2 overtakes P1.

**Q5.** Weights are given as 20, 30, 10, 40 points for four criteria. Write the weights as decimals, and say what happens to the scores if you instead use 2, 3, 1, 4 without dividing by the total.

**Q6.** Explain in two sentences why adding a new alternative can change the order of two existing ones in WSM.

**Q7.** For the CampusAI profit matrix of Lecture 8 (rows A, B, C; columns low, medium, high: A = 1.0, 3.4, 3.4; B = −3.0, 5.0, 7.4; C = −9.0, −1.0, 11.0) the probabilities are 0.25, 0.50, 0.25. Show that EMV is a weighted sum and compute it for B. *(Concept link only.)*

## Answers

**Q1.** Extremes: min price 200, max camera 10, max battery 4000.
P1: \(0.5(1)+0.3(0.8)+0.2(0.75)=0.5+0.24+0.15=\mathbf{0.890}\);
P2: \(0.5(0.8)+0.3(0.9)+0.2(1)=0.4+0.27+0.2=\mathbf{0.870}\);
P3: \(0.5(0.6667)+0.3(1)+0.2(0.875)=0.3333+0.3+0.175=\mathbf{0.808}\).
Ranking: **P1 > P2 > P3.**

**Q2.** (a) Min–max: fee range 6–10, goals 0.5–0.7, age 24–29. S1: \(0.4(0)+0.4(1)+0.2(1)=\mathbf{0.60}\); S2: \(0.4(1)+0.4(0)+0.2(0)=\mathbf{0.40}\); S3: \(0.4(0.5)+0.4(0.5)+0.2(0.6)=\mathbf{0.52}\). Winner **S1**.
(b) Ratio: min fee 6, max goals 0.7, min age 24. S1: \(0.4(0.6)+0.4(1)+0.2(1)=\mathbf{0.840}\); S2: \(0.4(1)+0.4(0.7143)+0.2(0.8276)=\mathbf{0.851}\); S3: \(0.4(0.75)+0.4(0.8571)+0.2(0.9231)=\mathbf{0.828}\). Winner **S2**. **Yes, the winner changes** (S1 → S2).

**Q3.** Price ≤ 85 removes C (95) and D (90). A (80, 7, 5), B (85, 8, 4), E (70, 6, 7) are feasible and none dominates another. Extremes: min price 70, max quality 8, min delay 4. A: \(0.5(0.875)+0.3(0.875)+0.2(0.8)=0.4375+0.2625+0.16=\mathbf{0.860}\); B: \(0.5(0.8235)+0.3(1)+0.2(1)=\mathbf{0.912}\); E: \(0.5(1)+0.3(0.75)+0.2(0.5714)=\mathbf{0.839}\). Winner **B**.

**Q4.** For P1: \(S_1(t)=\) score at \(t=0\) (price/battery split 5/7 and 2/7): \(\tfrac57(1)+\tfrac27(0.75)=0.9286\); at \(t=1\): 0.8. So \(S_1(t)=0.9286-0.1286t\). For P2: at \(t=0\): \(\tfrac57(0.8)+\tfrac27(1)=0.8571\); at \(t=1\): 0.9. So \(S_2(t)=0.8571+0.0429t\). Equal when \(0.0714=0.1714t\), i.e. \(t^*=5/12\approx\mathbf{0.417}\). Above about 41.7% camera weight, P2 leads P1.

**Q5.** Total = 100, so the weights are **0.20, 0.30, 0.10, 0.40**. Using 2, 3, 1, 4 gives weights summing to 10; every score becomes 10 times larger, so the **ranking is unchanged** but the scores are no longer on the 0–1 scale (and are not comparable to scores from other weight sets). Always divide by the total.

**Q6.** The normalization uses the current maxima and minima. A new alternative that sets a new maximum (or minimum) on a criterion rescales that whole column, which changes the existing alternatives' scores by different amounts, so their order can flip (Problem 6).

**Q7.** EMV\((B)=\sum_jp_j\Pi_{Bj}=0.25(-3)+0.50(5)+0.25(7.4)=-0.75+2.5+1.85=\mathbf{3.6}\) M KZT. It is the same operation as WSM, with scenario probabilities in place of criterion weights, and it also requires the weights (probabilities) to sum to 1.

# Part 5. Theory self-test, Lectures 1–8 (cover the answers and try)

**Lecture 1**

1. *What is cognition, and is thinking the same thing?* Acquiring, processing, storing and using information to guide understanding and behaviour. Thinking is only one part.
2. *Function vs process?* Function = what a system can do; process = how and in what order it happens over time.
3. *Why is an accurate image classifier not automatically a cognitive system?* It shows one function (perception); a cognitive system coordinates several functions with feedback.
4. *Memory vs learning?* Memory stores and retrieves; learning changes parameters, representations or policy.

**Lecture 2**

5. *Name the perception pipeline.* Raw data → acquisition → preprocessing → feature extraction → model → interpretation.
6. *What do Q, K and V mean?* Query = what is sought, Key = what is matched against, Value = the information that is combined.
7. *What does softmax do in attention?* Turns scores into non-negative weights that sum to 1.
8. *Why divide by \(\sqrt{d_k}\)?* Controls the size of dot products so softmax does not saturate.
9. *Give the four memory types of an AI system.* Parametric, contextual (working), external, episodic/application.
10. *RAG in one line.* Retrieve relevant documents, put them in the context, generate the answer; no retraining.
11. *What is catastrophic forgetting?* Updates for a new task degrade earlier abilities; reduce with replay, weight regularisation or separate parameters.

**Lecture 3**

12. *Data vs information vs knowledge, with one example each.* 38.5 → temperature 38.5 °C → a rule linking temperature to fever.
13. *How do you test that \(q\) follows from a knowledge base?* \(KB\wedge\neg q\) is unsatisfiable.
14. *Ontology vs knowledge graph?* Ontology = classes, properties and axioms (schema); KG = concrete facts as triples.
15. *Does a path in a graph prove inheritance?* No; follow only is-a edges and define is-a as transitive.
16. *Name two cognitive architectures.* SOAR (states and operators), ACT-R (modules modelling human cognition).

**Lecture 4**

17. *Which reasoning types give guaranteed conclusions?* Only deduction with true premises and valid form (sound argument).
18. *Why is abduction uncertain?* Several causes can explain the same observation; affirming the consequent is a fallacy.
19. *Heuristic vs bias?* Heuristic = a simplifying strategy (often useful); bias = a systematic judgement error.
20. *What is satisficing?* Stop at the first option that meets acceptable thresholds.
21. *Define anchoring and give a DSS example.* First number shapes later judgement; an analyst fixes on "87% risk" and ignores context.
22. *What went wrong in the fraud and academic-risk cases?* Model lacked context, human anchored and over-trusted the score; the failure is the whole process.

**Lecture 5**

23. *Agent loop?* Observe → reason → plan → act → evaluate → replan.
24. *Agent vs chatbot?* The agent uses tools and completes a task with verifiable steps; the chatbot only answers.
25. *Capability vs reliability?* Succeeding once is not consistent success; test repeated runs and failures.
26. *Tool, assistant, advisor, agent?* Human controls; AI supports work; AI informs the choice; AI coordinates actions toward a goal.
27. *In, on, out of the loop?* Human decides before the action; human monitors and can intervene; no human per decision.
28. *Why is "78% failure probability" not a decision?* You also need costs, consequences, resources, risk tolerance and alternatives.
29. *What can "92% match" mean, and what must you check?* Score, similarity or probability (undefined); check its definition, data quality, validation and bias.

**Lecture 6**

30. *List the seven elements of a decision problem.* Objective, alternatives, criteria, constraints, consequences, decision maker, information.
31. *Constraint vs criterion?* Constraint = hard limit applied first; criterion = property traded off in ranking.
32. *Certainty, risk, uncertainty?* Known outcomes; known outcomes and probabilities; outcomes without reliable probabilities.
33. *Structured, semi-structured, unstructured?* Clear procedure; model plus human judgement; no agreed procedure.
34. *Simon's four stages?* Intelligence, design, choice, implementation and feedback.
35. *DSS components and five types?* Data, model, knowledge, interface; data-, model-, knowledge-, document-, communication-driven.
36. *Descriptive, diagnostic, predictive, prescriptive?* What happened, why, what next, what to do.
37. *Four sources of DSS failure?* Bad data, wrong model, bias, hallucination.

**Lecture 7**

38. *WSM in one sentence.* Normalise each criterion so larger is better, multiply by weights, add; the largest sum wins.
39. *Why is WSM compensatory, and what is the fix for a must-have?* Strong values offset weak ones; make the must-have a constraint and remove violators first.
40. *WSM vs WPM vs TOPSIS?* Sum of weighted scores; product of scores to the power of weights (punishes weak scores); distance to ideal and worst points.
41. *What is CR and its rule?* Consistency ratio of AHP judgements, \(CI/RI\); acceptable if ≤ 0.10.
42. *Name the seven limits on interpreting results.* See Lecture 7 list; the most tested: a score is not a probability, a small gap is not a real advantage, changing the alternatives can change the ranking.
43. *What is swing weighting?* Weights from the value of moving a criterion from its worst to its best level.

**Lecture 8**

44. *When do you use EMV and when Wald, maximax, Savage?* EMV when credible probabilities exist; the others under uncertainty (pessimist, optimist, regret-minimiser).
45. *What does Hurwicz's \(\alpha\) mean?* Degree of optimism of the decision maker, not a probability.
46. *Why is EVPI an upper bound?* No real forecast can be worth more than perfect knowledge; \(EVSI\le EVPI\).
47. *Why is \(P(\text{high}\mid+)\ne P(+\mid\text{high})\)?* The system also says "+" at low and medium demand; Bayes' rule combines hit rates with priors (0.471, not 0.8).
48. *Why can criteria disagree and which is best?* They encode different attitudes to risk and information; none is universally best.

# Part 6. Cheat sheet

**WSM formulas**

| Item | Formula or rule |
|---|---|
| Benefit normalization | \(r=x/\max\) (ratio) or \((x-\min)/(\max-\min)\) (min–max) |
| Cost normalization | \(r=\min/x\) (ratio) or \((\max-x)/(\max-\min)\) (min–max) |
| WSM score | \(S_i=\sum_j w_jr_{ij}\), \(\sum_jw_j=1\) |
| Ranking | Largest \(S_i\) first |
| Weights from points | \(w_j=\text{points}_j/\text{total}\) |
| Equal weights | \(w_j=1/m\) |
| Sensitivity | \(S_i(t)=a_i+b_it\); \(t^*=(a_q-a_p)/(b_p-b_q)\); \(a_i=S_i(0)\), \(b_i=S_i(1)-S_i(0)\) |
| Constraint | Remove violators **before** scoring |
| Dominance | No worse everywhere, better somewhere → drop the dominated one |
| After removing or adding an alternative | **Recompute** maxima, minima and all scores |
| Interpretation | Score ≠ probability; small gap ≠ real advantage; state the weights and the normalization |

**What to write in a WSM answer, every time:** (1) criterion types, (2) normalization used, (3) the normalised table, (4) the weighted sum with substitution, (5) the ranking, (6) one sentence that names the conditions ("with these weights and ratio normalization, X ranks first").

**Key distinctions across the course**

| Pair | Difference |
|---|---|
| Function vs process | What it can do vs how it unfolds in time |
| Memory vs learning | Retain and retrieve vs change parameters or policy |
| Prediction vs decision vs action | Estimate vs choose vs execute |
| Data vs information vs knowledge | Values vs context vs relationships and rules |
| Ontology vs knowledge graph | Schema and axioms vs concrete triples |
| Deduction vs induction vs abduction | Guaranteed vs revisable generalisation vs plausible explanation |
| Valid vs sound | Correct form vs correct form and true premises |
| Heuristic vs bias | Strategy vs systematic error |
| Correlation vs causation | Association vs effect of an intervention |
| Model vs cognitive system | Input to output vs coordinated loop with memory, tools, feedback |
| Capability vs reliability | Can do once vs does consistently |
| In / on / out of the loop | Decides before / monitors and intervenes / absent |
| Constraint vs criterion | Hard limit before ranking vs trade-off during ranking |
| Risk vs uncertainty | Probabilities known vs not |
| Structuredness vs certainty | How well the procedure is defined vs how well outcomes are known |
| EVPI vs EVSI | Perfect vs imperfect information (EVSI ≤ EVPI) |
| \(P(+\mid S)\) vs \(P(S\mid+)\) | Hit rate of the signal vs probability of the scenario given the signal |

**Numbers to remember.** Lecture 7 suppliers with equal weights: D 0.9035, B 0.8542, A 0.8472, C 0.8295; AHP weights (0.1411, 0.4550, 0.1411, 0.2627) give winner C 0.9038; reliability-weight threshold about **40.16%**; CR limit **0.10**. Lecture 8 CampusAI: EMV A 2.80, B 3.60, C 0.00; Wald A, maximax C, Savage B; EVPI 1.9 M; \(P(\text{high}\mid+)=0.471\); EVSI 0.22 M. Lecture 6: \(E[X]=13\) million. Lecture 2: \(224\to222\) (3×3 conv), cosine 0.978 vs 0.365.
