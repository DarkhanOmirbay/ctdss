# Lecture 4 — Cognitive Reasoning, Heuristics, and Cognitive Biases

## Sources and coverage

- `Lecture_4_Cognitive Reasoning.pptx`: slides 1–58, read in order with rendered formulas and diagrams. Its note entry contains a slide-number placeholder.
- `Self-Check Questions (Lecture 4).docx`: 20 English questions and their Russian duplicates. All 20 are answered below once, in English.
- Root syllabus: Week 4 and reasoning/bias learning outcomes. Root PDF is a scanned syllabus rather than a textbook.
- No notebook or source program accompanies this lecture. Supplementary code below illustrates the concepts and is not presented as instructor code.

## 1. Reasoning in the cognitive cycle (slides 1–4)

**Cognitive reasoning** uses existing knowledge, facts, and new observations to derive conclusions, explain events, and support decisions. The lecture separates:

**Knowledge → reasoning → conclusion → evaluation → decision → action.**

A conclusion may be uncertain and still useful. Before acting, assess whether it is a logical consequence, a generalization, an explanatory hypothesis, or an analogy. Those have different evidential strengths.

## 2. Five reasoning types (slides 5–21)

| Type | Direction | Lecture example | Status of conclusion |
|---|---|---|---|
| Deduction | General rule + case → result | Mammals are warm-blooded; a whale is a mammal | Guaranteed if premises are true and inference valid |
| Induction | Observed cases/results → generalization | Many observed swans are white | Revisable; sampling matters |
| Abduction | Observation + candidate explanation → hypothesis | Wet road may indicate overnight rain | Plausible, not guaranteed |
| Analogy | Relevant shared properties → transferred expectation | Similar electric-car batteries may behave similarly in cold weather | Depends on relevance of similarities |
| Causal reasoning | Cause → mechanism → effect | Cooling under suitable conditions leads water to freeze | Requires causal justification and conditions |

### Deduction: formal structure

$$
\forall x\,[A(x)\rightarrow B(x)],\quad A(a)\quad\therefore B(a).
$$

`A(x)` denotes membership/property, `B(x)` another property, and `a` a particular object. The whale example instantiates the general rule and applies it to the known mammal.

**Clarification:** validity concerns the inference structure. A valid argument with a false premise need not establish a true real-world conclusion. A sound argument combines valid reasoning with true premises.

### Induction

From `A(a₁)∧B(a₁)`, ..., `A(aₙ)∧B(aₙ)`, one proposes that members of A generally have B. The slide's “probably ∀x(A(x)→B(x))” is a schematic generalization, not a formal proof of a universal statement.

Observing many white swans can support a frequency claim, but a black swan disproves “all swans are white.” Number of observations, representativeness, and alternative samples matter. “Usually” and “always” are different claims.

### Abduction

$$
A\rightarrow B,\quad B\quad\therefore\text{possibly }A.
$$

Rain may explain a wet road, but irrigation or a leak may also explain it. If this form were used to claim A with certainty, it would incorrectly affirm the consequent. Abduction proposes an explanation to investigate; it does not reverse implication into equivalence.

### The box-of-parts comparison (slide 14)

- Deduction: all parts in this box are metal; these came from this box; therefore these are metal.
- Induction: these came from this box and are metal; perhaps the box's parts are generally metal.
- Abduction: this box contains metal parts; these are metal; perhaps they came from this box.

The same facts support different inference tasks depending on what is known and what is being inferred.

### Analogy

Object A has properties `P₁,...,Pₙ,Q`; B shares `P₁,...,Pₙ`; hypothesize Q for B. Shared properties must be relevant to Q.

The lecture gives electric cars with similar motors/batteries and smartphones sharing a processor and 8 GB RAM. Similar hardware may support a performance expectation, but cooling, software, battery management, and workload can break the analogy. Similar appearance alone gives weak evidence.

### Causality versus correlation

Correlation is association. Causation means that changes in a cause produce changes in an outcome under the relevant conditions. A mechanism explains how that happens.

Improved grades after deploying a new educational system do not alone prove the system caused the improvement. Teaching changes, cohort differences, and assessment difficulty may explain the same observation. The freezing example is a simplified mechanism illustration; actual outcomes also depend on time and physical conditions.

**Connection to Ward:** a lower recorded glucose response after one meal does not prove that recommending that meal would cause the same improvement next time. Observational examples and counterfactual intervention effects must be distinguished.

## 3. Common-sense reasoning (slides 22–25)

**Common sense** uses background physical and social knowledge that is rarely stated explicitly. If Anna leaves ice cream in sunlight, the likely inference is melting: sunlight heats objects, heating raises temperature, and ice cream melts under suitable conditions.

People combine situation, experience, and world knowledge. AI combines input, learned representations, and context, potentially with external knowledge or tools. Challenges include unstated premises, ambiguous context, physical constraints, social conventions, exceptions, and inconsistent application of learned patterns. A plausible answer is not evidence that every relevant condition has been checked.

## 4. Heuristics and bounded rationality (slides 26–33)

A **heuristic** is a simplified strategy for making a useful judgment without exhaustive analysis. It reduces cognitive or computational cost. It can be appropriate and successful.

The restaurant example replaces comparison of every menu, price, review, location, and service rating with “a busy restaurant is probably good.” Popularity is a proxy; it may reflect location or discounts rather than quality.

**Bounded rationality:** decision makers have incomplete information, limited time, and limited attention/computation. **Ideal rationality** assumes enough access and resources to compare all relevant alternatives and consequences.

**Satisficing:** stop searching once an alternative meets acceptable thresholds. In the apartment example, acceptable price, neighborhood, and size may justify ending the search. This differs from proving a global optimum.

**Fast thinking** is automatic, associative, and low effort. **Analytical thinking** checks alternatives and intermediate steps. `2+2=4` is familiar; `27×43=27×40+27×3=1080+81=1161` benefits from deliberate calculation. Fast reasoning is not inherently wrong, and slow reasoning is not infallible.

A useful control question is: **What evidence could overturn my first answer?**

## 5. Cognitive biases and AI analogues (slides 34–48)

A **cognitive bias** is a systematic distortion of judgment. A heuristic is a strategy; bias is an error pattern that may result from using that strategy in unsuitable circumstances. One poor test grade does not establish that a student is bad at the entire subject: fatigue, preparation, and question difficulty are alternative explanations.

| Bias/effect | Human mechanism/example | Lecture's AI analogue | Better check |
|---|---|---|---|
| Anchoring | First information excessively shapes later evaluation | Prompt assumes server overload, and explanation ignores network/database/code alternatives | Compare independent hypotheses and evidence |
| Confirmation bias | Favor evidence supporting an existing belief | “Prove X is better than Y” elicits one-sided comparisons | Seek evidence against X and define common metrics |
| Availability heuristic | Easy-to-recall events seem more frequent | Common Python error explanations dominate over a rare encoding issue | Inspect actual traceback and base frequencies |
| Framing | Presentation changes judgment | Prompts emphasizing advantages versus problems produce different coverage | Ask a neutral question with symmetric criteria |
| Loss aversion | Losses may weigh more heavily than comparable gains | “Lose 10%” versus “retain 90%” changes recommendations | Express both frames and compare on the same objective |
| Overconfidence | Certainty exceeds evidence | A fluent but invented DOI sounds authoritative | Check the actual publication and identifier |
| Status-quo bias | Prefer familiar/current options without adequate comparison | Recommend a familiar neural approach for a small tabular task | Compare simpler baselines under the same evaluation |
| Automation bias | Over-trust a machine recommendation | Human rubber-stamps an AI alert | Require context and independent verification |

**Anchoring calculation:** a laptop shown as reduced from 500,000 ₸ to 350,000 ₸ appears 30% cheaper relative to the anchor. If its comparable market value is 330,000 ₸, the offer is actually 20,000 ₸, or about 6.06%, above that reference. The lecture's prices are illustrative.

**Framing clarification:** “list advantages” and “list problems” request different content. Different answers alone do not demonstrate irrational bias. A stronger framing experiment holds the decision, facts, options, and requested evaluation constant while changing only presentation.

Human biases can involve emotion, memory, and experience. Similar AI behavior can arise from training distributions, model architecture, probabilistic generation, and prompt/context dependence. Functional resemblance does not establish identical psychology. In particular, an LLM does not literally feel loss aversion merely because it reacts to loss-oriented wording.

### Reducing errors

For people: examine alternative explanations, use base rates, separate confidence from evidence. For AI: inspect data quality, test equivalent prompt formulations, verify external facts, and evaluate outputs independently. For the combined system: make inputs, assumptions, calculations, and the final human decision inspectable.

## 6. Case analyses and worked answers (slides 49–57)

### Unusual object rejected as an anomaly

A model may correctly identify something as unusual without establishing that it is harmful or invalid. Ask which data support rejection, what the detector was trained to detect, and whether legitimate rare examples are missing from training. The analyst may anchor on the label and seek only confirming evidence.

### Fraud alert

Normal behavior: purchases in Kazakhstan up to 100,000 ₸. New transaction: 850,000 ₸ in Germany at 03:15. The model signals high fraud likelihood; the analyst blocks it; later, the purchase proves legitimate during a trip.

**Model-level possibilities:** underrepresented legitimate foreign purchases, class imbalance, inappropriate threshold, missing trip context, or treating an anomaly score as a calibrated fraud probability. The example does not establish which cause actually occurred.

**Human-level mechanisms:** “high fraud” becomes an anchor; amount/country/time are interpreted only as confirmation; automation bias suppresses further checking.

**Improved sequence:** recommendation → context verification → alternative explanations → human decision. Check travel history, previous foreign transactions, authentication method, device, timing/timezone, and customer confirmation where appropriate. An anomaly is evidence for investigation, not proof of fraud.

### Academic-risk prediction: answers to slide 57

The model reports 87% risk from attendance, tests, LMS activity, and late submissions. The student was actually on an authorized international university competition trip and studied independently.

1. **Possible model errors/bias:** missing contextual variables, reliance on platform activity as a proxy for learning, unrepresentative training cases, or poor probability calibration. These are hypotheses, not demonstrated diagnoses of the model.
2. **Curator biases:** anchoring on 87%, confirmation bias toward absence/late work, and automation bias.
3. **Missing information:** authorized absence, competition participation, prior arrangements, independent learning, and current demonstrated mastery.
4. **Before deciding:** verify the attendance record and permissions, review current work, consult the student/instructors, inspect what the prediction actually means, and check model validation.
5. **Who failed?** The whole decision process: the model lacked relevant context and the human converted its prediction into a conclusion without checking. A score should trigger an appropriate review, not a predetermined judgment.

The 87% value is a scenario input, not a probability calculated in the lecture.

## 7. Supplementary Python illustrations

There is no lecture source code. These tiny examples make the distinction between a threshold strategy and exhaustive selection explicit:

```python
apartments = [
    {"id": "A", "rent": 180000, "area": 30, "district_ok": True},
    {"id": "B", "rent": 200000, "area": 45, "district_ok": True},
    {"id": "C", "rent": 190000, "area": 50, "district_ok": True},
]
# First acceptable option, in the supplied search order.
choice = next((a["id"] for a in apartments
               if a["rent"] <= 210000 and a["area"] >= 40
               and a["district_ok"]), None)
print(choice)  # B: satisficing, although C is cheaper and larger.
```

```python
original, offer, market = 500000, 350000, 330000
print((original - offer) / original)  # 0.3
print((offer - market) / market)      # approximately 0.060606
```

**Verification:** both standard-library examples were executed; outputs were `B`, `0.3`, and `0.06060606060606061`. They model a decision strategy and reference-point comparison, not human psychology.

## 8. All 20 self-check answers

1. **Reasoning and knowledge/data:** reasoning connects stored knowledge with current evidence to form conclusions and support decisions.
2. **Types:** deduction applies rules, induction generalizes, abduction explains, analogy transfers expectations, and causal reasoning investigates effects.
3. **Deduction conditions:** valid inference and true premises establish a true conclusion.
4. **Induction versus deduction:** observations do not exhaust all possible cases, so an inductive conclusion is revisable.
5. **Abduction uncertainty:** several causes can explain the same observation.
6. **Analogy versus induction:** analogy transfers from relevant similarities between cases; induction proposes a general pattern from observations. Superficial similarity risks false analogy.
7. **Causation versus correlation:** association alone does not show an intervention on A would change B; mechanisms and alternative causes matter.
8. **Common sense:** using generally implicit knowledge of the physical/social world.
9. **AI difficulty:** context and background assumptions are incomplete, ambiguous, and inconsistently represented.
10. **Heuristic:** an efficient simplification, often useful rather than necessarily erroneous.
11. **Why use it:** information, time, attention, and computational resources are limited.
12. **Bounded rationality:** decisions are made under those limits; ideal rationality assumes complete analysis is feasible.
13. **Fast versus analytical:** automatic pattern response versus deliberate checks; use analytical control for unfamiliar, ambiguous, or consequential judgments.
14. **Bias versus heuristic:** systematic judgment error versus a simplifying strategy that may or may not cause error.
15. **Anchoring:** excessive dependence on an initial number or assumption shifts later evaluations.
16. **Confirmation bias:** preferentially seek and interpret supporting evidence while neglecting disconfirmation.
17. **Availability:** ease of recall substitutes for measured frequency or probability.
18. **LLM prompt effects:** wording and context change conditional generation; repeated asymmetric errors may resemble human biases.
19. **Confident language:** fluent wording does not verify facts; inspect sources, calculations, and independent evidence.
20. **Reinforcing errors:** a model's incomplete result anchors a human who fails to check context; independent review and alternative hypotheses interrupt the cycle.

## 9. Revision summary and connections

Know which conclusions are guaranteed by their premises and which remain hypotheses. Do not equate association with causation, anomaly with wrongdoing, confidence with correctness, or a heuristic with a bias. Retain the human verification step even when a model supplies a precise-looking number.

Lecture 3 provides the knowledge structures; Lecture 4 explains how conclusions can be formed or distorted. Lecture 6 turns this into explicit decision problems. For Assignment 4, expose criteria, weights, eligibility rules, and sensitivity results so a user can inspect the basis for a recommendation.
