# Lecture 1 — Introduction to Cognitive Technologies and Cognitive Systems

## Sources and coverage

- Primary: [Лекция_1.pptx](Лекция_1.pptx), slides 1–41, read in order. Slide 41 is blank. Text, tables, and image-based diagrams were checked against rendered slides; the package contains no substantive additional speaker notes.
- Supporting: [course syllabus](../eng_Syllabus_Cognitive%20technologies_2026.docx), course objectives, Week 1 outline, and assessment rubric.
- The root `CognitiveTechAndDecisionSupportSys_BiloshchytskaS_FULL_0001.pdf` is a 15-page **scanned syllabus**, despite its textbook-like filename. It supports course context, not an additional textbook chapter. The books listed in the syllabus are references, not supplied full texts.
- No executable code or notebook is supplied for this lecture. The small Python example below is explicitly supplementary.

## 1. What the course means by cognition (slides 1–8)

**Cognition** is the set of processes used to acquire, process, store, and use information to understand an environment and guide behavior. It includes perception, attention, memory, learning, reasoning, decision-making, planning, and communication. Thinking is one part of cognition rather than a synonym for the whole process.

| Term | Meaning | Example |
|---|---|---|
| System | Interconnected elements working together toward a purpose | Email server, client, database, users, and message transport |
| Technology | Methods, processes, instruments, and tools used to obtain a result | SMTP, IMAP, and POP3 protocols supporting email |
| Function | What a system or component can do | Store a message or recognize speech |
| Process | How actions unfold over time | Receive, filter, store, and display a message |

A function answers **what can it do?** A process answers **how and in what sequence?** A system is the organized whole; technology supplies the means by which it works.

The lecture contrasts three processing patterns:

1. Traditional software: input → predefined algorithm → output.
2. Intelligent system: analyze data, learn patterns, classify, or predict.
3. Cognitive system: perception → attention → memory → reasoning → decision → action → learning.

The third sequence is a functional teaching model. Real implementations may combine stages, use feedback, or execute operations in parallel. Machine learning alone does not establish an integrated cognitive architecture.

**Road-sign example:** a person sees a sign, selects it for attention, recognizes it, retrieves its meaning, decides what to do, and acts. The circular diagram on slide 7 emphasizes that outcomes feed learning and later perception.

## 2. Foundations and technologies (slides 9–13)

The image on slide 9 connects six disciplines around the question of how an intelligent agent perceives, understands, learns, and acts:

| Discipline | Contribution |
|---|---|
| Psychology | Perception, memory, and behavior |
| Neuroscience | Brain mechanisms and neural processes |
| Artificial intelligence | Artificial implementations of intelligent behavior |
| Linguistics | Language understanding and production |
| Philosophy | Questions about mind, knowledge, and reasoning |
| Computer science | Algorithms, computation, and systems |

**Cognitive technologies** model, support, or implement cognitive functions. Examples are natural language processing (NLP), large language models (LLMs), computer vision, speech recognition, machine learning (ML), knowledge representation, AI agents, and multimodal AI.

A **cognitive system** integrates several of these functions into a coordinated architecture. An accurate image classifier demonstrates perception; an agent that uses perception, stored context, rules, decisions, and feedback demonstrates a broader cognitive profile.

| Property | Information system | Intelligent system | Cognitive system: lecture emphasis |
|---|---|---|---|
| Data processing | Present | Present | Present |
| Learning | Usually absent | Often present | Integrated with behavior/adaptation |
| Reasoning | Limited | Possible | Important architectural role |
| Memory/context | Primarily stored records | May be present | Used functionally in current behavior |
| Adaptation | Limited | Possible | Important |
| Decision maker | Usually user | System and/or user | System working with user |
| Cognitive functions | Not the organizing principle | Selected functions | Interacting functions |

These categories form a continuum. The comparison is a course framework rather than a strict universal taxonomy.

**Functional analogy:** AI memory is not human recollection; mathematical attention is not awareness; neural-network weights are not a biological brain. Reproducing a function does not prove reproduction of its human mechanism or subjective experience.

## 3. Cognitive functions and implementation evidence (slides 14–23)

### Perception

Acquiring and interpreting input: text, images, audio, video, or sensor measurements. An autonomous vehicle combines camera, LiDAR, and radar into a representation of its surroundings. A useful analysis identifies both the raw input and the representation produced.

### Attention

Selecting information relevant to the current task and suppressing noise. AI implementations include feature selection, filtering, relevance ranking, and neural attention. These mechanisms need not resemble conscious human attention.

### Memory

- **Working memory:** the current task and active session context.
- **Long-term memory:** persistent knowledge, user profiles, or a vector database.
- **Episodic memory:** stored interactions and events.

A tutor remembering an error within one conversation differs from a tutor retrieving the same error a week later. Persistence and retrieval must both be demonstrated; merely storing data does not show its effect on a decision.

### Knowledge representation

The image on slide 17 identifies six forms: rules, semantic networks, ontologies, knowledge graphs, embeddings, and model parameters. Rules make conditions explicit; graphs store relationships; embeddings represent learned features numerically; model parameters encode distributed patterns. Lecture 3 develops these distinctions.

### Learning and adaptation

- **Offline learning:** training before deployment; parameters may remain fixed during use.
- **Online learning:** updating a model during operation using new observations.
- **Context adaptation:** changing output using current context without changing model parameters.

Remembering a user preference and using it in a later answer can change system behavior without retraining the model. Evidence of learning must say **what changed**: weights, memory, a policy, or context.

### Reasoning

Using available information to derive conclusions. The lecture lists rule-based, logical, probabilistic, causal, and LLM-based approaches. Rule-based reasoning applies IF–THEN conditions; probabilistic reasoning handles uncertainty; causal reasoning concerns effects of causes or interventions rather than association alone.

### Decision-making versus prediction and action

A prediction estimates a state of the world. A decision selects what should be done given goals, alternatives, and constraints. An action executes the selection.

The slide's **illustrative**, unvalidated example is: predicted disease probability 82% → recommend an additional diagnostic test → schedule the test. The probability alone does not specify the appropriate action or who is responsible for it.

### Planning

Constructing a sequence of actions toward a goal. A research assistant may search → filter → extract findings → compare → summarize. A single generated answer is not sufficient evidence of a planner.

### Communication

Interaction with users, other AI systems, external APIs/databases/tools, or the environment. Channels include text, speech, visual interfaces, and physical or software actions. Explanation and clarification are important parts of user interaction.

### Self-evaluation and reflection

Checking outputs, finding errors, revising conclusions, requesting information, and changing plans. A model saying “I checked” does not prove a check occurred. Evidence could instead be an independently verified equation, a failed test triggering revision, or an explicit uncertainty gate.

## 4. Worked case: a cognitive mathematics tutor (slides 24–33)

The task is `2x + 5 = 17`; the student answers `x = 5`.

$$
2x+5=17 \Rightarrow 2x=12 \Rightarrow x=6.
$$

Substitution verifies the result: `2(6)+5=17`, whereas `2(5)+5=15`. An incorrect final answer does **not** uniquely identify which intermediate step failed. The tutor needs the student's working or a follow-up question.

| Function | Tutor behavior |
|---|---|
| Perception | Parse the equation, answer, and any intermediate work |
| Attention | Focus on the step relevant to the error |
| Working memory | Retain the current equation and dialogue |
| Long-term/episodic memory | Retrieve repeated errors from previous sessions |
| Knowledge | Apply algebraic transformation rules |
| Reasoning | Compare expected and observed steps; form a tentative error explanation |
| Decision | Choose an appropriate instructional response |
| Planning | Select a sequence of follow-up exercises |
| Communication | Explain or ask a useful question |
| Reflection | Check whether the next attempt shows improvement |

The five candidate responses on slide 31 are: give the correct answer, give a hint, explain the preceding step, request another attempt, or give an easier problem. Selection depends on the error, student level, previous attempts, and learning objective.

The image on slide 32 supplies a four-stage learning plan: easier equations → practice moving terms → work with negative values → return to the original difficulty and verify mastery. This is an explicit sequence directed toward a goal.

The infinity-loop diagram on slide 26 connects perception, attention, memory/knowledge, and analysis/decision. Feedback makes the interaction iterative rather than a one-shot correction.

### Supplementary Python illustration

This is an arithmetic check, **not** the full tutor and not source lecture code:

```python
student_answer = 5
correct_answer = (17 - 5) / 2
is_correct = 2 * student_answer + 5 == 17
print(correct_answer, is_correct)  # 6.0 False
```

The calculation verifies correctness but cannot determine the student's misconception, retrieve history, or choose a teaching plan. It uses only Python's standard arithmetic. **Verification:** executed during note preparation; output was `6.0 False`.

## 5. Applications, profiles, and limitations (slides 34–39)

Applications include tutors, virtual assistants, autonomous vehicles, medical decision support systems (DSS), recommendation systems, robots, and agents. Each has a different combination of functions.

The recommendation-system case includes perception of behavior, preference/history memory, training from interactions, relevance prediction, and limited decision-making. The lecture identifies explanations, long-term user planning, and reflection as possible gaps. These are questions to investigate in a particular implementation, not universal absences across all recommenders.

A **cognitive profile** evaluates each function separately, with evidence and limitations. Slide 36 gives an illustrative profile: high perception/memory/training capability, medium attention/decision capability, and low reasoning/planning/reflection. These qualitative labels are teaching examples, not measured scores or a current benchmark of every LLM.

A useful evaluation table contains: function → implementation level → concrete mechanism → evidence → limitation. Avoid treating a marketing label, an attractive interface, or the presence of an LLM as proof.

The lecture highlights unreliable reasoning, weak causal inference, limited persistent memory, dependence on training data, hallucinations, and unreliable self-assessment. **Clarification:** broad statements such as “online learning is absent” describe the lecture's assumed systems, not an impossibility for all AI systems. Claims about “true understanding” also depend on the definition used.

### Classification exercise, slide 38

- **Calculator:** executes arithmetic algorithms; little evidence of an integrated cognitive architecture.
- **Spam filter:** learns a classification boundary, but usually has a narrow functional scope.
- **LLM chatbot:** provides language interaction and contextual behavior; inspect external memory, verification, planning, and tools before judging the whole system.
- **Autonomous agent:** potentially integrates perception, planning, action, and adaptation; actual implementation evidence is still required.

## 6. Self-check answers (slide 40)

1. **What is cognition?** Acquiring, processing, storing, and using information to guide understanding and behavior.
2. **What is a cognitive technology?** A method or tool supporting one or more cognitive functions, such as speech recognition or knowledge representation.
3. **What is a cognitive system?** An artificial system coordinating several cognitive functions in its operation.
4. **AI versus cognitive AI?** AI is the broader field; the course uses cognitive AI to emphasize integrated functions and their interaction.
5. **Is ML sufficient?** No. A trained classifier can remain a narrow perception-to-label component.
6. **Memory versus learning?** Memory retains and retrieves information; learning changes learned representations, parameters, policies, or behavior. Storage alone is not parameter training.
7. **Prediction versus decision?** Prediction estimates; decision chooses an action using goals and constraints.
8. **Is an LLM a cognitive system?** It implements some functional analogues, but the answer depends on the complete architecture, including persistent memory, action selection, planning, and feedback.

## 7. Revision summary and connections

Cognitive functions should be identified through mechanisms and evidence. Their integration matters more than their names. Separate memory from learning, prediction from decision, and decision from action. Treat human–AI comparisons as functional analogies.

Lecture 2 explains computational implementations of perception, attention, memory, and learning. Lecture 3 explains representations and architectures. Lectures 4–6 develop reasoning, modern AI systems, and formal decision support. For the assignments, use the cognitive-profile table to distinguish demonstrated functionality from proposed extensions.
