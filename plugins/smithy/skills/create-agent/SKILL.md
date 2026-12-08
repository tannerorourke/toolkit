---
name: create-agent
description: Reason through the design of an agent or multi-agent system before building it, deciding what done means, who owns state and writes, whether a second agent pays for itself, what each context sees, how work is verified, and when it escalates, and ending in an approved design brief. Use when the user asks to create, build, design, or scope an agent, subagent, orchestrator, agent harness, agent team, or unattended agent run, asks "should this be multi-agent", "can we parallelize this with subagents", or "how should I structure this agent", is writing a file under .claude/agents, or reports an agent or worker that declares done early, loops, burns tokens, guesses instead of asking, or produces incoherent parallel work. Do NOT use to dispatch work to agents that already exist (use executor:brief), to author a skill (use the create-skill skill), to write a Workflow script (use workflow-authoring), or for Claude API and SDK mechanics (use claude-api).
metadata:
  author: Tanner O'Rourke
  version: 0.2.0
  source: State of the Art in Autonomous Plan-to-Implementation Coding Agents (October 2026), an unpublished research report this skill's author did not write
---

# Create agent

This skill ends with a design brief the user has approved. In it, every agent, model, and loop names the requirement it buys, and every rule that must hold names the mechanism that holds it. Agent files come after the brief.

An agent here is a model in a loop that chooses its own next action. One model call at a fixed point in a pipeline is a step, and a role with no judgment in it is a script.

The rules come from published results on coding agents, collected in October 2026. `references/evidence.md` holds each number with its source and a grade for how far to trust it.

## Critical

- **One writer per shared artifact.** Shared means two units depend on it: the spec, the contracts, the task state, the merged result. Parallel writers need disjoint ownership and a deterministic check per unit. When either is missing, serialize the writes.
- **Write the done-check before the agent.** An agent optimizes whatever its verifier measures, and a worker never edits its own check.
- **A rule that must hold is a mechanism outside the model.** A hook, a permission, a tool allowlist, a credential scope, or a separate process holds an invariant. A prompt line steers quality and guarantees nothing.
- **Never rely on the executor to ask.** A worker may raise an event. Every failure the design must catch also has a trigger outside the worker. An irreversible or outward-facing action always blocks, and it is denied while no human is present.
- **Write no agent file before the user approves the brief.**

## Six requirements, six layers

No single technique meets all six. Each is bought by a different layer, and a design that names one layer has left five requirements to chance.

| Requirement | Means | Layer that buys it |
| --- | --- | --- |
| Correctness | The output is right | Executable checks outside the worker, plus a reviewer in a clean context |
| Token cost | Spend per finished task | What each context holds, the quality of the spec, a cheap executor model |
| Speed | Wall-clock to finish | Read-only fan-out, a fast executor, parallel writers that each sit behind a deterministic check |
| Autonomy | It runs long with no human | State in files that survives a context reset, and escalation defaults that let work continue |
| Decomposition | The work splits into units | A task graph with owned paths and dependencies |
| Issue-surfacing | A problem reaches someone who can act | Typed escalation events with triggers outside the executor |

## Before the first decision

- Read what the request points at: the plan, the workspace, and the checks that already exist.
- Name the harness the agent will run in (Claude Code, the Agent SDK, a scheduled job). The mechanisms of step 11 come from it.
- When the user arrives with a design, run it through the sequence and open the brief with a verdict on it.
- Ask only what the user alone can answer, in one batch, each question with a recommended default. Proceed on the defaults and mark each one ASSUMED.
- Read `references/evidence.md`, and quote a number only with its grade.

## Design sequence

Work the twelve decisions in order, and return to an earlier one when a later one changes it.

### 1. Rank the requirements

Decide which of the six bind for this agent and which the user will trade away. Pass: a ranked list with the top two named.

### 2. Write the done-check

State done for each unit of work as a command with a pass or fail result. A unit falls into one of three cases:

- **A check exists.** Use it, and confirm it can fail.
- **A check is missing and can be written**, as with untested code. Writing it is the first unit of work. An agent other than the one it will grade writes it, and it is frozen once it is shown to fail when the behavior is removed.
- **No executable check can exist**, as with taste, prose, or open research. Split the unit until the part a check can reach stands alone, name the human or the rubric that judges the rest, and end the agent's autonomy at that judge.

Pass: every unit has a check the worker can run and cannot edit, or a named judge.

### 3. Take the lowest rung that passes

| Rung | Shape | Take it when |
| --- | --- | --- |
| 1 | Fixed pipeline, no loop | The steps are known in advance |
| 2 | One agent in a loop | The steps depend on what the agent finds |
| 3 | One writer plus read-only subagents | Exploration crowds the writer's context, or its own review misses defects |
| 4 | Owner plus parallel writers | The rung below would miss a deadline, and the work splits into units that pass step 5 |

Measure the rung below against the done-check before leaving it. When no run is possible before the build, make that measurement the first unit of the build (a pilot on a few units) and mark the rung provisional. Coordination lowered results on sequential work in the scaling study (`analogy`), and rung 4 multiplies token cost. Pass: every agent past the first names the requirement it buys and what it costs.

### 4. Name the owner and the roles

One owner holds the plan, the task state, and every write to a shared artifact. Make the owner a script when its work is scheduling with no judgment in it. A subagent contributes findings and writes nothing shared. At rung 4 a worker writes inside what it owns and nowhere else.

| Role | Context it gets | Tools | Returns |
| --- | --- | --- | --- |
| Explorer | Fresh, holding the question | Read-only | A short summary of findings, never raw output |
| Reviewer | Fresh, holding the diff or output alone | Read-only | Findings, as advice to the writer |
| Advisor, on a stronger model | The writer's full context, or a handoff of the task, the output, and the attempts so far | Read-only | A recommendation when the writer is stuck |
| Worker, at rung 4 | Fresh, per step 6 | Write, inside what it owns | Its output and a progress note |

Give every read-only role read-only git (`status`, `diff`, `log`, `show`, `blame`), and hold it with a PreToolUse hook on Bash that denies every other command for that role. Read-only means it writes nothing, never that it cannot see history.

Pass: one owner per shared artifact, and one row per role.

### 5. Gate parallel writers

Skip this step below rung 4. Two conditions hold for every unit, or the writes serialize: the unit owns paths and runtime resources (a database, a port, a cache) no other unit touches, and it has a deterministic check of its own. Keep a sequential chain inside one worker. Freeze the contracts (the signatures, schemas, and formats two units share) before the work splits, and let the owner alone change them. Where the contract is shared code, build and review that code as its own unit first. Pass: each parallel unit lists what it owns, its check, and its dependencies.

### 6. Budget each context

Input tokens dominate cost, and reads are most of them. For each agent, list what enters its context, what is kept out, and what it returns. A worker gets its task, the slice of the contracts it touches, a map of the workspace, and the decision log. It never gets the owner's transcript. Keep whatever the agent needs to stay consistent with decisions already made, because over-trimming produces incoherent output. Give each task a token budget, set from a measured run and marked ASSUMED until then, and treat an overrun as an escalation. Pass: the three lists per agent, and a budget per task.

### 7. Put durable state in files

Whatever must survive a context reset lives in files the agent reads at session start and updates at session end: the task list with status, a progress log, a decision log, a setup script. Agent-written state is JSON or YAML, and a worker can write its own status field and nothing else. The instruction file is a map of about 100 lines that points to deeper docs. Pass: a fresh session resumes from the files with no transcript.

### 8. Build the verification ladder

Order the checks from cheapest to most expensive:

1. an automatic check on every action (for code, the type-checker and linter)
2. a check targeted at the unit
3. a check of the whole output, end to end
4. a gate that blocks completion until those pass
5. a reviewer in a clean context
6. on a run of many cycles, a judge that decides after each cycle whether to continue or restart fresh

Gates block and reviewers advise: the writer filters a reviewer's findings against the user's intent and logs each one it rejects. The agent that did the work never grades it, and a reviewer handed the worker's own report is grading that report. A gate counts a check that did not run as a failure. A green gate is the one route to done: whatever runs the gate sets the status, or re-runs the check before trusting a status the worker set. Pass: every route to done passes through a gate.

### 9. Type the escalations

Left to themselves, agents asked for clarification in 1 to 2 percent of cases (`study`). Put a trigger outside the executor (a hook, a script, or a separate agent) on each failure the design must catch, with a threshold:

- a gap or contradiction in the spec
- the same gate failing N times
- a budget overrun
- a write outside what the worker owns
- a protected check that changed, or a check the worker reports as wrong
- an irreversible or outward-facing operation
- a finding that invalidates a sibling's assumptions, which the integration check backs when no worker reports it

The evidence gives no threshold values. Set each from a measured run and mark it ASSUMED until then.

Each event carries the task, a severity, the evidence, the options considered, a recommended default, and a blocking flag. Route it up the chain that exists: advisor, then owner, then human. Batch every ambiguity found at spec time into one question set before execution starts. A non-blocking event proceeds on its default and is logged for review. A blocking event parks its unit while the run continues with the rest, and with no human present the unit stays parked until one returns. Pass: every trigger has a threshold, a route, and a blocking flag.

### 10. Allocate models by role

Put the strongest model on the spec, orchestration, and review, and a fast cheap model on the volume of execution with an advisor behind it. Routing between strong models by task strength works better than a weak model escalating by difficulty, because a weak primary misjudges when it needs help. Compare models inside this harness; a published score belongs to the harness that produced it. When the agent runs in the user's own harness, model tiers set in the user's instruction files override this step. Pass: each role has a model and a reason.

### 11. Bind each invariant to a mechanism

List every rule whose violation breaks the design (ownership, protected checks, the done gate, approval for a risky operation) and name the mechanism that enforces it. Pair each preventive mechanism with a check after the fact, such as a diff against owned paths or a hash of each protected file, because a hook on the edit tools misses a write made through the shell. Mark a mechanism UNCONFIRMED until it is checked against the harness's docs. Pass: no invariant rests on a prompt.

### 12. Choose the measures

Track resolved tasks per dollar, wall-clock, escalation precision and recall (asked when needed, against needless asks), and the defect rate under a held-out check stronger than the one the agent ran against. Build the held-out check by withholding part of the checks from every worker. Where no labels exist yet, run first with the human as the gate and count how often the human changes the output. For a one-off run, the held-out check is the measure that matters. A benchmark pass rate alone is not a measure. Pass: each measure has a source, and the held-out check exists.

## Output

Fill `assets/design-brief.md` and present one full brief in the conversation, or in the Agents section of the plan file when one is open for this work. Mark each departure from a Critical rule or a step's pass condition with its reason. Flag any dependence on an open problem listed in `references/evidence.md` and name the fallback. Build nothing until the user approves the brief.

For an agent that writes code, start from `references/coding-agent-architecture.md` and record where the design differs.

## Premises

Each rule holds where its premise holds, inside coding as much as outside it. Record each check in the brief.

| Rule | Premise |
| --- | --- |
| One writer | Decisions in the output interact: shared style, interfaces, or facts |
| Done-check first | An executable check exists or can be written for every unit |
| Parallel writers behind checks | The units separate cleanly and each has a deterministic check |
| State in files | The work outlasts one context window |
| Typed escalation | The task can arrive underspecified or become blocked |

The evidence was measured on coding agents. For another domain, quote it as support for the structure of a decision, mark the rest of the reasoning `inference`, and offer a `counsel:research` run where the design turns on a topic the evidence file lists as outside it.

## Diagnose an existing agent

Open `references/diagnosis.md`, map each symptom to the layer that failed, and rework the step it names. The output is the diagnosis (symptom, failed layer, fix) followed by the sections of the brief that change, and nothing else from the template. Write the full brief when the fix changes the rung or the owner.

## References

- `references/evidence.md`: every number behind the rules above, by step, with source and grade; the rules this skill inferred; the open problems a design must never depend on; what the evidence leaves uncovered. Open before step 1.
- `references/coding-agent-architecture.md`: a worked instance for a plan-to-implementation coding agent, with the pipeline, the task-graph fields, the six escalation events, and the Claude Code mechanism for each decision. Open when the agent writes code.
- `references/diagnosis.md`: symptoms of a failing agent, each mapped to the layer that failed and its fix. Open when an agent already exists and misbehaves.
- `assets/design-brief.md`: the template the Output section fills.

## See Also

- create-skill: sibling; authors a skill, the instructions an agent loads, where this skill designs the agent itself.
- counsel:brainstorm: related; works an idea that is still open, and owns the plan file a brief can live in.
- counsel:opinion: related; stress-tests a brief that is contested or costly to reverse.
- counsel:research: related; refreshes an evidence row that names a model, a score, or a price before the user builds on it, and covers a topic the evidence file lists as outside it.
- squire:use-voice: related; governs the prompt text inside an agent file, in the executor-instruct voice.
- executor:contract, executor:brief: related; write checkpoint contracts and dispatch work to agents that exist.
- workflow-authoring: related; writes a Workflow script.
- claude-api: related; covers Claude API and Agent SDK code.
- The `claude-code-guide` agent: related; answers Claude Code mechanics such as agent file frontmatter, hook events, and worktree isolation.
