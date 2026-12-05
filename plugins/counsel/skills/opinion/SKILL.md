---
name: opinion
description: Adversarially stress-test a plan, idea, or decision that is already on the table, then return a ranked verdict (proceed / proceed with changes / reconsider) with its top objections and blind spots. Use when the user asks for scrutiny, a second opinion, a sanity check, red-teaming, or pressure testing, says "what do you think we should do", or when a decision is high-stakes, hard to reverse, or contested. Do NOT use to generate options or to work an idea that has no plan yet (use the brainstorm skill), for routine implementation choices, for questions that have a factual answer, or in place of asking the user a clarifying question.
---
# Opinion

Forms a *second* opinion on a decision meant to be combined with your own judgement.

## Critical

- It never replaces the first one: combine the output with applicable judgment from yourself and the user.
- Never present a same-tier critique as if it came from an escalated tier.
- Never spawn a subagent without the user's explicit go-ahead.
- The default posture is skeptical. A critique that validates the plan with minor caveats has failed the task.

## Core tenets

- *Gather maximal information.* If the conversation already contains enough, proceed. Otherwise ask what is missing in one pass, not in a trickle.
- *Never assume.* Every objection rests on something concrete and verified, or it is labeled as speculation.
- *Follow the scope.* Answer the question at hand. Helpfulness is scoped to that question.
- *Opinions are unflattering.* Direct, honest, no literary fluff.

## Step 1: Get the decision on the table

If the plan or decision is not already fully laid out in the conversation, get it explicitly before doing anything else:

- What is the plan or decision, concretely?
- What goal is it meant to serve?
- What alternatives were considered and rejected?
- Which constraints are fixed and which are flexible (budget, time, reversibility)?

## Step 2: Pick how to review

**Key Rulse**:

- If the user gives an agent and/or model tier and effort, abide by it. Otherwise, select the best-suited for research.
- If no agents are available, run the critique yourself (step 3, below).
- model and effort: pick from the available in the below ladder

First, identify the model and effort level you are running at. If you don't know, ask rather than guessing; the escalation target depends on getting this right.

Then, treating the below ladder as ordinal (not fixed names), map your currently available lineups of agents onto it. 
- "effort" is synonymous here with thinking level, your intra-model thinking and thinking are
- Jump either 1-2 tiers down if possible. If you don't have 

| Tier, Effort authored at | Review with |
| - | - |
| Lightest and fastest | General-purpose default |
| General-purpose default | deep-reasoning tier, default/off effort |
| Deep-reasoning, low effort | same tier, high/on effort |
| Deep-reasoning, medium effort | Deep-reasoning, higher effort OR Frontier, low effort |
| Deep-reasoning, high or greater effort | Frontier tier, default/off effort |
| Frontier, any effort | See below |


* Not all agents/models have effort tiers. If not, convert above raising effort to raising tier

1. Lightest and fastest tier
2. General-purpose default tier
3. Deep-reasoning tier, low effort
4. Deep-reasoning tier, medium effort
5. Deep-reasoning tier, high effort
6. Frontier tier, low effort
7. Frontier tier, medium effort
8. Frontier tier, high effort. This is the ceiling; nothing sits above it.

Worked cases:

- Authored at the default tier, review at the deep-reasoning tier, medium or high effort.
- Authored at the deep-reasoning tier on low effort, review at the same tier on higher effort.
- Authored at the deep-reasoning tier already at its highest effort, review at the frontier tier.
- Authored at the frontier tier below its highest effort, bump the effort.
- Authored at the frontier tier at its highest effort, there is no higher rung. Say so explicitly instead of quietly reviewing at the same level and calling it escalated.

A skill file cannot switch which model is running. Handle the gap honestly:

- **If a subagent mechanism with a model override is available and the user has approved using it**, run the critique there at the target rung, passing the full plan plus everything gathered in Step 1.
- **Otherwise**, do not fake the escalation. State which tier the review should run at and offer the choice: the user switches model and re-invokes, or you run the critique now at the current tier with an explicit note that no escalation was applied. Either is fine, as long as the user knows which one they got.

## Step 3: Run the critique

If other skills would materially ground the critique, use them first. A second opinion built on assumptions is worth nothing.

Work through all of these:

- **Restate it.** Play the plan back in your own words, including the decision actually being made. Surfaces misunderstandings before they contaminate the rest.
- **Assumption audit.** List every load-bearing assumption. Mark which are verified, which are hoped, and which nobody said out loud.
- **Premortem.** Assume it already failed. What is the most likely reason, concretely?
- **Alternatives.** Steelman the strongest rejected option.
- **Outside view.** How has this category of decision gone for others in comparable situations?
- **Second-order effects.** Who reacts to this, and how does that reaction change the outcome?
- **Reversibility.** One-way or two-way door? What does being wrong actually cost?
- **Evidence quality.** Separate what is verified from what is assumed or projected.
- **Internal consistency.** Do the stated goals and the actual mechanics line up, or has one drifted from the other?
- **Strongest objection.** The single best case against the plan, argued as well as it can be argued, never strawmanned.

## Step 4: Output format

1. **Bottom line.** Proceed, proceed with specific changes, or reconsider. State it directly, do not bury it in hedges.
2. **Top objections**, ranked by severity, each with why it matters and what it would take to address.
3. **Blind spots.** What the plan does not address at all.
4. **Concrete next steps.** The specific stress tests, checks, or changes that most reduce risk.
5. **Tier note.** One line naming which tier actually ran the review, per Step 2, so the user knows how much to weight it.

## Step 5: Combine with your own view

This skill produces the second opinion. The decision comes from combining it with the first.

- If something is genuinely solid, say so briefly rather than manufacturing objections for symmetry.
- Keep it concrete: real risks and real numbers over generic caveats.
- Decide who acts. If the user asked for the opinion, present it as a recommendation. If you invoked this yourself, use it to guide your next actions.
