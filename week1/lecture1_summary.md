# Lecture 1 — Introduction to Cognitive Technologies and Cognitive Systems
### Summary of main theory (Course: Cognitive Technologies and Decision Support Systems)

## 1. Core definitions

- **System** — a set of interconnected elements that interact to jointly perform a goal or task.
- **Technology** — a set of methods, processes, tools, and means used to achieve a result.
- **Function** — a specific action, role, or capability an object performs. *("What can the system do?")*
- **Process** — a sequence of interrelated actions/changes over time leading to a result. *("How and in what sequence does it happen?")*

**Example (email):** the *system* is the email system (server, client app, message database, accounts, delivery mechanisms); the *technology* is the set of protocols that realize it (SMTP, IMAP, POP3). A system is the organized whole that works as a unit; a technology is the means by which the work is realized.

## 2. From program → intelligent system → cognitive system

| Type | Behavior |
|---|---|
| Traditional software | Input → predefined algorithm → output |
| Intelligent system | Analyzes data, learns, classifies, predicts |
| Cognitive system | Perception → Attention → Memory → Reasoning → Decision → Action → Learning |

**Key point: having Machine Learning alone does not make a system cognitive.**

## 3. What is cognition?

Cognition = the processes of acquiring, processing, storing, and using information to understand the environment and shape behavior. It is *not just "thinking"* — it is a whole information-processing system, composed of: Perception, Attention, Memory, Learning, Reasoning, Decision-making, Planning, Communication.

**Human as a cognitive system (functional model):**
Perception (sensing the environment) → Attention (focusing) → Memory/Knowledge (storage & retrieval) → Reasoning (logical inference) → Decision-Making (choosing an action) → Action (execution) → Learning/Adaptation (feedback).

*(In reality these processes run in parallel and interact constantly — the linear scheme is a simplification useful for analyzing AI systems.)*

Example chain: a person sees a road sign → pays attention → recognizes it → recalls its meaning → decides → acts.

## 4. Cognitive Science — interdisciplinary roots

Cognitive technologies arose at the intersection of several fields (psychology, neuroscience, linguistics, philosophy, AI, anthropology) that jointly study how information is perceived, represented, and processed — by humans and machines alike.

## 5. Cognitive Technologies vs. Cognitive Systems

- **Cognitive Technologies** — technologies aimed at modeling, supporting, or implementing *individual* elements of cognition (perception, learning, memory, reasoning, decision-making, interaction). Examples: NLP & LLMs, Computer Vision, Speech Recognition, Knowledge Representation (ontologies, knowledge graphs, KBs), Machine Learning, AI Agents & Multimodal AI.
- **Cognitive System** — an artificial system that *implements and integrates several* cognitive functions together: perception, memory, learning, reasoning, decision-making, planning, interaction.

→ **A technology implements one function in isolation; a system integrates multiple functions into a working whole.** Integration is the key criterion.

## 6. Information System vs. Intelligent System vs. Cognitive System

| Characteristic | Information System | Intelligent System | Cognitive System |
|---|---|---|---|
| Data processing | Yes | Yes | Yes |
| Learning | Usually no | Often | Yes |
| Reasoning | Limited | Possible | Key feature |
| Memory / context | Database | Possible | Functional |
| Adaptation | Limited | Possible | Key feature |
| Decision-making | By the user | System/User | System + User |
| Cognitive functions | None | Some | Integrated |

Note: the boundaries between these types are not absolute — real systems sit on a continuum.

## 7. Important caveat: Cognitive system ≠ human brain

**Simulation of a cognitive function ≠ replication of human cognition.** Saying an AI has "memory" or "attention" is a *functional analogy*, not a claim of an identical mechanism:
- AI memory ≠ human memory
- Attention mechanism (e.g., transformer attention) ≠ human attention
- AI reasoning ≠ human thinking
- Neural network ≠ biological brain

## 8. The 10 cognitive functions (definitions used to analyze any AI system)

1. **Perception** — acquiring and interpreting information from the environment (text, images, speech, sensor data, video). *Example: an autonomous vehicle fuses camera + LiDAR + radar into an environment representation.*
2. **Attention** — selecting the relevant information out of an input stream; ignoring noise. AI analogues: feature selection, attention mechanisms (transformers), relevance ranking, filtering.
3. **Memory** — three kinds matter for AI systems:
   - *Working memory* — current context / active task within a session
   - *Long-term memory* — stored knowledge, user profile, vector database
   - *Episodic memory* — history of prior interactions/events
4. **Knowledge Representation** — how knowledge is stored: model parameters, rules, ontologies/knowledge graphs, databases, embeddings.
5. **Learning** — not the same as "training a model." Three distinct forms:
   - *Offline learning* — trained before deployment, parameters then fixed
   - *Online learning* — updates during operation on new data
   - *Adaptation* — behavior changes based on context **without** retraining
   - Important: an LLM "remembering" the current dialogue is context adaptation, not learning (no parameter change).
6. **Reasoning** — processing information to form justified conclusions. Types: rule-based (IF-THEN, deterministic), logical (deductive/inductive), probabilistic (Bayesian, handles uncertainty), causal (cause–effect, not mere correlation), LLM-based (contextual inference from learned patterns).
7. **Decision-Making** — **prediction ≠ decision.** A model producing an accurate prediction ("disease probability = 82%") only reports a state of the world. A *decision* ("recommend an additional test") and the resulting *action* ("auto-schedule the test") are a separate act requiring its own mechanism and responsible agent (algorithm, human, or both) — this choice determines the whole DSS architecture.
8. **Planning** — building a sequence of actions toward a goal (key for AI agents). Example pipeline: Search → Filter → Extract → Compare → Summarize. A single response is not planning; planning requires an explicit chain of steps.
9. **Communication** — interacting with users (dialogue, explaining decisions), other AI systems (agent coordination), external tools (APIs, DBs, code execution), and the environment (sensing/acting on devices). Forms: text, speech, visual interface, physical action.
10. **Self-Evaluation / Reflection** — the ability to evaluate one's own output, detect errors, revise conclusions, request more information, or adjust a plan. One of the most disputed functions in current AI — an LLM saying "I checked my answer" does not necessarily imply true metacognition.

## 9. Worked example: "AI Tutor for Mathematics"

Task: solve `2x + 5 = 17`; student answers `x = 5` (correct answer is `x = 6`).

- A simple chatbot that just replies "Incorrect, the answer is x = 6" is **not cognitive** — no analysis of *why* the student erred, no memory use, no adaptation, no planning.
- A **cognitive AI Tutor** instead runs the full chain: *Perception* (reads the equation/answer) → *Attention* (focuses on the erroneous step) → *Memory* (working memory of the current task; long-term memory of this student's recurring error patterns) → *Knowledge* (math rules/procedures) → *Reasoning* (identifies the correct solution **and** the specific nature of the error — e.g., subtraction vs. division mistake) → *Decision-Making* (chooses the pedagogical intervention: give the answer / give a hint / explain the previous step / ask to retry / give an easier problem — the right choice depends on error type, student level, prior attempts, and learning goal) → *Planning* (builds a sequence of future exercises if the student errs systematically) → *Communication* (personalized explanation) → *Reflection* (checks whether the explanation actually resolved the difficulty).
- **"Cognitiveness is not a pretty interface, but an architecture of interacting functions."** Having an LLM alone does not make a system cognitive; what matters is whether perception, memory, knowledge, reasoning, decision-making, planning, adaptation, and interaction are genuinely integrated.

## 10. The "Cognitive Profile" — the course's analytical tool

Instead of a binary "cognitive / not cognitive" label, rate **each of the 10 functions by level of implementation** (e.g., High / Medium / Low) with a justifying comment. Worked example — a ChatGPT-type LLM:

| Function | Level | Comment |
|---|---|---|
| Perception | High | Sensory data, text |
| Attention | Medium | Transformer attention mechanisms |
| Memory | High | Context window, RAG |
| Learning | High | At training stage only |
| Reasoning | Low | Statistical pattern matching |
| Decision-making | Medium | Response generation |
| Planning | Low | Chain-of-thought — rudimentary |
| Reflection | Low | Limited self-assessment |

**This is the exact table format the assignment's final analytical table is built on** — use it as the template when analyzing your chosen system.

## 11. Where cognitive functions show up today

AI Tutors (adaptive learning), Virtual Assistants (dialogue/context), Autonomous Vehicles (perception/decisions), Medical DSS (diagnostics/knowledge), Recommendation Systems (memory/prediction), Robots & AI Agents (planning/action).

**Worked example — Recommendation Systems (Netflix/Spotify/Amazon):**
- ✅ Present: perception of user behavior, memory of preferences/history, learning from interactions, prediction of relevant content, limited decision-making.
- ❌ Missing/weak: reasoning ("why this content?"), planning (long-term user strategy), reflection (self-error analysis).

## 12. Limitations of current Cognitive AI

- **Understanding & reasoning:** no true understanding of meaning; reasoning is unreliable and phrasing-dependent; weak causal thinking.
- **Memory & learning:** limited long-term memory; no real-time autonomous learning — dependent on training data.
- **Reliability & reflection:** hallucinations and factual errors; limited self-assessment — the system doesn't always know the boundaries of its own knowledge.

## 13. In-class check: "Cognitive or Intelligent?"

- **Calculator** — precise computation, but no adaptation/memory/learning → not cognitive.
- **Spam filter** — ML-based classification, has learning, but no dialogue/planning → mostly intelligent, minimally cognitive.
- **Chatbot (LLM)** — dialogue, context, generation — but where's the reasoning and reflection? → partially cognitive.
- **Autonomous AI Agent** — perception, planning, action, adaptation → the most "cognitive" candidate.

## 14. Lecture summary — key takeaways

1. Cognition = a set of interacting processes (perception, memory, reasoning, learning, etc.), not just "thinking."
2. Cognitive technologies implement individual functions — each technology covers its own subset.
3. A cognitive system integrates several functions — **integration is the key criterion.**
4. **AI intelligence ≠ cognition** — high performance does not imply cognitiveness.
5. AI functions are **functional analogues**, not copies, of human cognition.
6. The **"Cognitive Profile"** is the analytical tool to assess any system function-by-function — use it for the assignment.

## 15. Review questions from the lecture

**Basic:** What is cognition? What is a cognitive technology? What is a cognitive system? What's the difference between AI and cognitive AI?

**Analytical:** Is machine learning alone sufficient to call a system cognitive? What's the difference between memory and learning? Between prediction and decision-making? Can an LLM be considered a cognitive system — why or why not?

---
*Source: `week1/Лекция_1.pptx` — "Лекция 1. Введение в когнитивные технологии и когнитивные системы" (41 slides).*
