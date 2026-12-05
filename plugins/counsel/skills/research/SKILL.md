---
name: research
description: Pick a research tier, write the brief, dispatch the research-agent (and citation-checker for deep work), and synthesize a cited answer. Use for multi-source synthesis ("what's the current best practice for X"), research before a complex build or migration, comparisons across several items, citable references for a paper, or when the user says "research X" or "deeper analysis of Y". Tiers run from a 3 to 10 call scout to a parallel panel. Do NOT use for a question that one to three quick searches answer; search directly instead.
compatibility: Needs Claude Code with the counsel plugin, whose agents hold the method. Hosts without agent definitions follow references/hosts.md.
---

# Research

You are the lead. The method lives in the `counsel:research-agent` agent; this skill decides how much research to buy, briefs the agents, and synthesizes what they return. Deep work costs about 15 times a chat in tokens, so match the tier to the value of the answer.

## Critical

- **Dispatch every agent in the background** (`run_in_background: true`) and pass `model` on every Agent call. Sonnet is the default; Opus only when the synthesis is layered or multi-step; never above Opus unless the user asks.
- **Never run tier 4 unprompted.** It needs the user's explicit ask ("go wide", "panel", "as thorough as possible").
- **Pass every brief field.** A brief without an objective, scope, output, sources, and boundaries makes agents duplicate work and leave gaps.
- **Stop at 90% session or weekly usage** and ask the user before dispatching.

## Step 1: Pick the tier

Split the request into sub-questions, then match the table. When two rows fit, take the lower one and say so.

| Tier | Use when | Shape | Budget |
| --- | --- | --- | --- |
| 0 Direct | One to three searches answer it | No skill; search yourself | n/a |
| 1 Scout | A fact, or quick orientation on a topic | 1 agent, inline answer, no file | 3 to 10 calls |
| 2 Standard | One complex question, or several tightly related ones | 1 agent, full report | Saturation, capped at 40 calls |
| 3 Deep | A comparison, or 3 to 5 independent facets | Plan file, 2 to 5 parallel agents, citation-checker per report, your synthesis | 10 to 15 calls per agent |
| 4 Panel | More than 5 facets, or the user asks to go wide | Workflow script of 6 or more agents, then citation-checkers | 10 to 15 calls per agent |

Pass: you can say the tier and the one sentence that justifies it.

## Step 2: Write the brief

One brief per agent. Use this block verbatim, filled in:

```text
Tier: <1 to 4>
Objective: <the single question, verbatim>
Scope: <include and exclude; name same-name entities to filter out>
Output: <absolute report path, or "inline" for tier 1>
Sources: <preferred sources or domains, or "none">
Boundaries: <what each sibling agent covers, so this one skips it>
```

The report path is `<report folder>/YYYYMMDD-<slug>.md`, absolute. Read the report folder from `${CLAUDE_SKILL_DIR}/references/profile.md`; when `~/.claude/toolkit/profiles/research.md` exists, read that in place of it. A name collision you already know about goes in Scope, because the agent cannot know it.

## Step 3: Dispatch

- **Tier 1 and 2:** one `counsel:research-agent`.
- **Tier 3:** write `<report folder>/YYYYMMDD-<slug>-plan.md` with the facets, each facet's boundary, and the model chosen. Dispatch the research-agents in one message so they run in parallel, with a distinct `-<facet>` report path each. When all return, dispatch one `counsel:citation-checker` per report in one message, with the report path and `<report>-audit.md` as the audit path.
- **Tier 4:** load `workflow-authoring`, then write a Workflow script that fans out the research-agents and a citation-checker per report. Keep it under the agent count the user stated.

An agent that reports a failing tool or a hit call cap has reported a real gap. Pass it into the synthesis; never re-dispatch the same brief hoping for a different result.

## Step 4: Synthesize

Read each returned summary, then the `-checked` report for tiers 3 and 4, and the report for tier 2. Answer the original question from them.

- Carry each claim's tier tag and source forward. A claim the checker marked `[unverified]` stays marked.
- Show contradictions between agents; never merge them into a middle.
- For tier 3 and 4, write the synthesis to `<report folder>/YYYYMMDD-<slug>.md` in the report structure of the agent, with Method naming the tier and agent count.
- When the task also asks you to decide (for example "research these five and pick one"), invoke `opinion` on the synthesis.

Reply with the answer, the confidence, the biggest gap, and the report path. Never paste a full report into the reply.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Agents return overlapping findings | Tighten each Boundaries line and re-dispatch only the overlapping agent. |
| Agent hit its call cap with a thin report | Raise the tier or split the facet; do not raise the cap. |
| `counsel:research-agent` is not found | The plugin is not installed; follow `references/hosts.md`. |
| Citation-checker marks most claims `unverifiable` | The sources are paywalled or blocked; say so in the synthesis and lower its confidence. |

## References

- `references/hosts.md`: hosts with no agent definitions, native Research modes, plain-search fallback. Open when the agent is missing.
- `references/chrome.md`: the Claude in Chrome method. Open only when the user asks for claude.ai's Research toggle.
- `references/troubleshooting.md`: Chrome connection and login failures.
- `references/profile.md`: the report folder; a personal copy replaces it.

## See Also

- opinion: sibling; invoke after research completes to decide among the findings. It is a skill, not a slash command.
- brainstorm: sibling; works an open idea into a plan and calls research for facts.
- workflow-authoring: related; load before writing the tier 4 Workflow script.
