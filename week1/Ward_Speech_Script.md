# Ward — Presentation Speech Script

**Practical Assignment 1 — Analysis of Cognitive Functions in a Modern AI System**
System: Ward — an autonomous daily coaching agent for chronic-condition management
Team: Darkhan Omirbay · Yerzen Arman · Beknur Yerzhanov
Matches: `Assignment1_Presentation_Ward.pptx` (9 slides) · ~14–16 min total

**Speaker split:** Darkhan — Slides 1–3 · Yerzen — Slides 4–6 · Beknur — Slides 7–9

---

## Slide 1 — Title — *Darkhan* (~30s)

Good [morning/afternoon], everyone. We're Darkhan, Yerzen, and Beknur, and for this assignment we designed and analyzed Ward — a proposed AI system that autonomously coaches people managing a chronic condition like diabetes through their daily food and activity decisions. We're going to walk you through what Ward does, score it against all ten cognitive functions from lecture, and then defend why — unlike most systems, including the one from our earlier draft, Corti — we think Ward earns a full "Yes" on every single one.

*(hand off to Yerzen's section starts after Slide 3 — Darkhan continues through Slide 3)*

---

## Slide 2 — What is Ward? — *Darkhan* (~55s)

**Explanation:** Ward isn't science fiction — it's a proposed extension of a product category that already exists. Apps like January AI and Supersapiens already pair a continuous glucose monitor with AI to give people coaching suggestions. What they don't do is act on those suggestions themselves. Ward closes that gap: it makes the day-to-day coaching decision — what to eat next, whether to walk after a meal — on its own, within a scope the person already agreed to.

**Evidence:** This isn't hand-waving — January AI published a real cohort study in January 2025, in *npj Digital Medicine*, on 944 users. Healthy users' time-in-range went from 74.7% up to 85.5%; people with type 2 diabetes went from 49.7% to 57.4%; average weight change was about 3.3 pounds over 33 days. That's the real foundation we're extending.

---

## Slide 3 — How it works, and where it stops — *Darkhan* (~55s)

**Explanation:** The pipeline has four steps that Ward runs entirely on its own: perception — reading the glucose sensor plus meal photos and voice logs; attention — figuring out which of those signals actually matters right now; reasoning — working out *why* a reading spiked; and then decision — actually telling the person what to do next, no approval needed. That's steps one through four, and that's the whole autonomous loop.

**Limitations:** But there's a fifth path, and it's the one hard line Ward never crosses by itself: if something looks like a genuine medical emergency, not just a lifestyle blip, it doesn't try to handle that with lower confidence — it hands the whole thing off to a doctor as a completely separate action. That boundary is what lets us honestly claim full autonomy on the coaching side without being reckless on the medical side.

*(hand off to Yerzen)*

---

## Slide 4 — Ward's cognitive profile: 10 for 10 — *Yerzen* (~4–5 min — the core of the talk)

**Explanation (intro):** This is the heart of our analysis. We went through the same ten cognitive functions from lecture — the same ones you'd use to grade ChatGPT or an AI Tutor — and for each one, we're going to tell you what Ward actually does, what evidence supports calling it a full "Yes," and where the honest limitation is. Every function has a real caveat — a "Yes" was never meant to mean "perfect."

### 1. Perception
- **Explanation:** Ward pulls together the glucose sensor stream, meal photos read by computer vision, voice logs transcribed by speech recognition, and wearable activity and sleep data — several different input types fused together.
- **Evidence:** This is a direct extension of what January AI and Supersapiens already do in production.
- **Limitations:** It's only as good as the input — a missed meal log, a miscalibrated sensor, or a misread food photo quietly degrades everything downstream of it.

### 2. Attention
- **Explanation:** Out of a constant stream of numbers, Ward has to pick out the handful of moments that actually matter — a real dangerous trend, not just normal after-meal noise.
- **Evidence:** That's literally the value proposition of a coaching app over a raw glucose readout — January AI's 2026 predictive-glucose feature is built around exactly this kind of triage.
- **Limitations:** A pattern the model hasn't seen before can slip through, and if it over-alerts, people just start ignoring it — alert fatigue is a real risk.

### 3. Memory
- **Explanation:** Ward keeps a long-term, person-specific history — months of how this particular person's glucose responds to specific foods, and which past nudges they actually followed.
- **Evidence:** This is the whole premise of personalization in this category — January AI's newer EHR integration pushes memory even further, into full medical history.
- **Limitations:** That's sensitive health data, which raises real privacy questions, and a long memory can anchor the system to old patterns if the person's situation changes — a new medication, weight loss, anything like that.

### 4. Knowledge Representation
- **Explanation:** There are two layers here — a general nutrition and physiology knowledge base, and a second, personal layer of this specific person's own triggers, like "rice at dinner spikes this person, but not at lunch."
- **Evidence:** That combination — general plus personal — is what makes the advice tailored instead of generic.
- **Limitations:** The general knowledge needs to stay current as nutrition science evolves, and that personal layer is weak for a brand-new user who hasn't built up history yet — that's a real cold-start problem.

### 5. Learning
- **Explanation:** Ward doesn't ship with a frozen model. It keeps updating what works for this specific person as new results come in, on top of a general model it starts with.
- **Evidence:** January AI's own published numbers — that time-in-range improvement over just 33 days — is exactly this kind of adaptive, within-person learning in action.
- **Limitations:** Learning from one person is a small-sample problem. Early weeks don't have much signal, and the system can latch onto a short-term fluke, like a chaotic travel week, and treat it as the new normal.

### 6. Reasoning
- **Explanation:** When a reading spikes, Ward doesn't just report the number — it tries to explain *why*: was it the meal, the timing, stress, bad sleep, skipped activity?
- **Evidence:** That causal-explanation layer is the actual differentiator of this whole "AI health coach" category versus a plain glucose display.
- **Limitations:** Real life is messy — bad sleep and a heavy dinner can happen the same night, and the system can't always cleanly untangle which one actually caused the spike.

### 7. Decision-Making
- **Explanation:** And here's the big one — Ward actually decides. What to eat next, whether to walk after a meal, how to adjust tomorrow's plan — it does this itself, no per-decision approval, because these are lifestyle nudges inside a scope the person already agreed to.
- **Evidence:** This is precisely what today's real products *don't* do — January AI and Supersapiens generate suggestions for a human to act on. Ward is the proposed system that closes that loop.
- **Limitations:** That autonomy is deliberately capped at lifestyle coaching. Anything that looks medical gets escalated to a doctor instead — a safety boundary we chose on purpose, not a gap in what the system can do.

### 8. Planning
- **Explanation:** Ward doesn't just react moment to moment — it builds a forward-looking weekly meal and activity plan around the person's actual goals.
- **Evidence:** That multi-day horizon is what separates a coaching relationship from a simple alert system.
- **Limitations:** Real life disrupts plans constantly — travel, social events, getting sick — so it has to replan often, and a plan built on a few weeks of data might not hold up across a whole season.

### 9. Communication
- **Explanation:** Ward talks to the person like a coach — plain language, supportive tone — and separately sends a structured clinical summary to the doctor only when it escalates something.
- **Evidence:** That dual-register communication mirrors real digital-health product design, and January AI's EHR feature shows the "talk to the medical system" half already emerging for real.
- **Limitations:** Getting tone right for someone anxious about their health is genuinely hard — too alarming and you cause stress, too casual and they stop trusting it.

### 10. Self-Evaluation / Reflection
- **Explanation:** Ward tracks which of its own past nudges the person actually followed, and whether following them was linked to a better outcome — then it adjusts what kind of nudges it gives that person next.
- **Evidence:** This is a loop today's apps mostly leave open — they publish population-level study results, but they don't usually turn "did my own advice actually work" back into the product itself.
- **Limitations:** Outcomes are confounded by a hundred things outside the app's view — a good day could just be luck, not the nudge — so its self-assessment is a noisy signal, same as any real-world reflection loop.

---

## Slide 5 — From recommendation to decision — *Yerzen* (~50s)

**Explanation:** So if you remember one contrast from this whole talk, make it this one. Today's real apps are good at everything up to the decision — they perceive, they learn, they reason — and then they stop and wait for the human to notice and act. Ward is the same pipeline, but it closes that last step itself.

**Evidence:** And we want to be precise about why that's a real "Yes" and not us stretching the definition: the assignment's own question is "does it decide autonomously, or only recommend?" Within its actual product scope — lifestyle coaching — Ward decides. That's not a partial answer.

*(hand off to Beknur)*

---

## Slide 6 — Limitations — *Yerzen, closing this section* (~50s)

**Explanation:** Even with ten "Yes" ratings, we don't think this system is flawless — and neither does the assignment expect that. Three limitation themes cut across almost every function we just walked through.

- **Cold start:** memory, knowledge representation, and learning all depend on accumulated personal data — a brand-new user just gets weaker advice at first, and that's a real fairness concern, not a minor detail.
- **Confounded ground truth:** reasoning and reflection both depend on real-world, uncontrolled data — sleep, stress, diet, and illness all tangle together, and Ward can't run a controlled experiment on someone's actual body to fully separate them.
- **Scope-limited autonomy, by design:** decision-making is fully autonomous specifically *because* we drew a hard line at anything medical — that's a deliberate safety choice, and it's the reason the "Yes" on decision-making holds up without being reckless.

*(hand off to Beknur)*

---

## Slide 7 — Is Ward a cognitive system? — *Beknur* (~55s)

**Explanation:** So, pulling this all together — our verdict is that Ward is fully cognitive, within the scope we defined for it. All ten functions aren't just present in isolation — they actually feed into each other: perception feeds attention, memory and knowledge feed reasoning, reasoning feeds the autonomous decision and the plan, and outcomes feed back through reflection into what it does next.

**Evidence:** That's a materially stronger case than a narrow perception-to-prediction pipeline — like Corti, which we looked at earlier and which clearly failed on decision-making, planning, and reflection — and it's even stronger than the real products in Ward's own category today, which stop at recommendation.

**Limitations (important caveat):** One thing we want to be upfront about, straight from the lecture: a "Yes" on implementation means the function is genuinely present and doing real work — it does not mean it's identical to how a human does it. Ward's memory, reasoning, and planning are strong functional analogues, not replicas, of human cognition.

---

## Slide 8 — Next steps — *Beknur* (~55s)

**Explanation:** A ten-for-ten profile doesn't mean there's nothing left to improve — it means the next improvements are about making each function *more robust*, not about adding a missing one.

**Future suggestions:**
1. **Controlled "A/B days"** — have the app occasionally suggest small controlled experiments, so Reasoning can move beyond just observing real life toward something closer to a real causal test.
2. **Federated learning across users** — share learned patterns across the user base, with privacy preserved, to directly fix the cold-start problem for brand-new users.
3. **Causal outcome attribution** — upgrade Reflection from "did a good day happen after a nudge" toward a more rigorous test of whether the nudge actually caused it.
4. **Tone personalization** — calibrate how Ward communicates based on each person's own health anxiety and health literacy, instead of one fixed coaching voice for everyone.

---

## Slide 9 — Thank you / Questions — *Beknur* (~15–20s)

That's our analysis of Ward. Thank you for listening — we're happy to take any questions.

---

*Practice tip: Slide 4 is the longest section by far (all ten functions) — if you're running short on time, the Explanation + Evidence lines carry the argument; the Limitations lines are what a sharp question in Q&A will probe, so know them cold even if you compress them when speaking.*
