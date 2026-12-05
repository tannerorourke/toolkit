# Agent design brief: [name]

**Job:** [one sentence: what it produces, from what input, for whom]

**Trigger and harness:** [what starts a run and how often; where it runs]

**Verdict on the proposed design:** [when the user arrived with one: keep, change, or replace, with the reason in one line]

## Premises

| Premise | Holds? | Consequence for the design |
| --- | --- | --- |
| Decisions in the output interact | | |
| An executable check exists or can be written for every unit | | |
| The units separate cleanly, each with a deterministic check | | |
| The work outlasts one context window | | |
| The task can arrive underspecified or become blocked | | |

## 1. Requirements, ranked

| Rank | Requirement | Binds? | Layer that buys it |
| --- | --- | --- | --- |
| 1 | | | |

Traded away: [the requirement, and what the user accepts in its place]

## 2. Done-check

| Unit of work | Check (a command, or the named judge) | Who wrote it, and how it was shown to fail | Can the worker edit it? |
| --- | --- | --- | --- |
| | | | |

## 3. Shape

Rung: [1 fixed pipeline, 2 one agent, 3 one writer plus read-only subagents, 4 owner plus parallel writers]

Why the rung below fails: [the requirement it misses; measured, or argued with the pilot that will measure it]

| Agent or script | Role | Model, and why | Tools | Writes to | Buys, and costs |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

| Agent | Enters its context | Kept out | Returns | Budget per task |
| --- | --- | --- | --- | --- |
| | | | | |

Parallel units, when the rung is 4:

| Unit | Owned paths and runtime resources | Check | Depends on | Budget |
| --- | --- | --- | --- | --- |
| | | | | |

## 4. Durable state

| File | Holds | Who writes which fields |
| --- | --- | --- |
| | | |

## 5. Verification ladder

| Order | Check | Mechanism | What it blocks |
| --- | --- | --- | --- |
| | | | |

## 6. Escalation

| Event | Trigger and threshold | Raised by | Route | Blocking? | Default when non-blocking |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

## 7. Invariants

| Rule that must hold | Mechanism | Check after the fact | Confirmed against the docs? |
| --- | --- | --- | --- |
| | | | |

## 8. Measures

| Measure | Where the number comes from | Held-out? |
| --- | --- | --- |
| | | |

## 9. Risks

- Departures from a Critical rule or a step's pass condition, each with its reason:
- Differences from the reference architecture, for an agent that writes code:
- Open problems this design comes close to, each with its fallback:
- Evidence quoted, each number with its grade and whether it was refreshed:
- Expected token cost against a single agent (a judgment: predicting cost is an open problem):

## 10. Assumptions and questions

| Assumed | Changes the design if wrong? |
| --- | --- |
| | |

Questions for the user, each with a recommended default:
