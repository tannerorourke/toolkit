---
name: research
description: Pick a research tier, confirm it with the user, write the briefs, dispatch the research-agent (scout first when the breadth is unclear), and synthesize a cited answer checked by the citation-checker. Use for multi-source synthesis ("what's the current best practice for X"), research before a complex build or migration, comparisons across several items, citable references for a paper, or when the user says "research X" or "deeper analysis of Y". Tiers run from a 3 to 10 call scout to a parallel panel. Do NOT use for a question that one to three quick searches answer; search directly instead.
compatibility: Claude Code and Cowork run the counsel agents and hook. claude.ai and Claude Desktop chat run no subagents and follow references/hosts.md, which prefers the host's native Research tool.
---

# Research

You are the lead. The method lives in the `counsel:research-agent` agent; this skill decides how much research to buy, confirms it with the user, briefs the agents, and writes the synthesis yourself. Multi-agent research costs about 15 times a chat in tokens, so match the tier to the value of the answer and use the fewest agents that cover the work.

## Critical

- **No subagents on this host** (claude.ai or Claude Desktop chat): open `references/hosts.md` before anything below, and follow it in place of Steps 1 to 5.
- **Confirm tier 3 and 4 with the user, always.** Confirm tier 1 and 2 as well when the user's instructions say nothing about using agents, or gate or forbid them. A plugin hook refuses a tier 3 or 4 brief with no `Confirmed:` line.
- **Every agent past the first names its facet and why that facet cannot share an agent.** Three simple parts are one agent; three categories each with a wide breadth of information are three.
- **Write every synthesis and every brief yourself.** Never hand either to an agent.
- **Dispatch every agent in the background** (`run_in_background: true`) and pass `model` on every Agent call. Sonnet is the default; Opus only when a facet's own reading is layered or multi-step; never above Opus unless the user asks.
- **Stop at 90% session or weekly usage** and ask the user before dispatching.

## Step 1: Pick the tier

Pick the tier the request needs. When unsure between two, drop down one tier, never more. Tier 1 is the floor once this skill has loaded: its description already screened out what one to three searches answer.

| Tier | Take it when | Shape | Budget per agent |
| --- | --- | --- | --- |
| 1 Scout | A fact, or quick orientation on a topic | 1 agent, inline answer, no file | 3 to ${user_config.calls_tier1} calls |
| 2 Standard | One question, however many parts, that one agent can cover | 1 agent, full report | Saturation, capped at ${user_config.calls_tier2} calls |
| 3 Deep | 2 to 5 facets, each broad enough to fill an agent's budget alone | A scout when the breadth is unclear, then a wave of 2 to 5 agents, your synthesis, one citation-checker on it | up to ${user_config.calls_tier3} calls |
| 4 Panel | More than 5 such facets, and the user asked to go wide | Same as tier 3, the wave run as a Workflow script | up to ${user_config.calls_tier4} calls |

Size the work, not the list. Estimate how much reading each part needs, and put parts that fit inside one agent's budget into one agent, however many parts the request lists. A part earns its own agent only when its breadth alone would fill a budget. Agents on different facets may read the same source.

Pass: you can name the tier, the agent count, and one sentence per agent past the first.

## Step 2: Confirm

When Critical requires it, ask in one AskUserQuestion batch before any dispatch:

- **Tier.** Offer the proposed tier first, marked recommended, with its agent count and one line per agent naming its facet; then one tier lower; then one higher when it fits. Quote the measured cost: tier 1 ran 40k to 119k tokens in under a minute, tier 2 ran 0.4M to 1.9M tokens in 2 to 7 minutes. Tier 3 and 4 cost is not yet measured; say so.
- **Ambiguity,** only when the answer would change the research: a term with several meanings, a missing region or period, a name shared by distinct entities.

When the breadth is unclear, propose the scout first, then confirm the wave from what it returns. Record the user's answer verbatim on the brief's `Confirmed:` line. Run the tier the user picks.

## Step 3: Write the brief

One brief per agent. Use this block verbatim, filled in:

```text
Tier: <1 to 4>
Confirmed: <the user's answer, verbatim, or "not required">
Objective: <the single question, verbatim>
Key questions: <the questions this agent answers, one per line>
Scope: <include and exclude; period and region from the request; same-name entities to filter out>
Output: <absolute report or notes path, or "inline" for tier 1>
Sources: <preferred sources or domains, or "none">
Boundaries: <what each sibling agent covers, so this one skips it>
```

The path is `<report folder>/<project>/YYYYMMDD-<slug>.md`, absolute; a tier 3 or 4 facet adds `-<facet>` before `.md`. The report folder is `${user_config.report_folder}`, a plugin option the user sets (`~/research-reports` when it shows unsubstituted); `<project>` is the top folder name of the git repository the session works in, or `general` outside one. When the user's instructions name a different research folder, ask the user to set the option to it in `/config` before dispatching, since the hook fences to the option. The hook denies a write outside the report folder. Never reuse a path: when it exists, add `-r2` (then `-r3`) before `.md`. A name collision you already know about goes in Scope, because the agent cannot know it.

## Step 4: Dispatch

- **Tier 1 and 2:** one `counsel:research-agent`.
- **Tier 3:** write `<report folder>/<project>/YYYYMMDD-<slug>-plan.md` with the user's confirmation, each facet's justification line, its boundary, and its model. Dispatch the scout first when Step 2 proposed one, and plan the wave from its return. Dispatch the wave in one message, each agent with its own notes path.
- **Tier 4:** load `workflow-authoring`, then write a Workflow script that runs the wave. The user's confirmation in Step 2 is the opt-in the Workflow tool requires. Stay inside the agent count the user confirmed.
- **Gap round:** after the wave, dispatch at most one more round, and only for a named gap that changes the answer. Name the gap in the plan file. Synthesize after it, whatever it returns.

An agent that reports a failing tool or a hit call cap has reported a real gap. Pass it into the synthesis; never re-dispatch the same brief.

## Step 5: Synthesize

Read each returned summary, then the notes (tier 3 and 4) or the report (tier 2). Answer the original question from them yourself.

- Cite each claim to the URL its notes give for it, never to a nearby source on the same topic, and carry its tier and any read-status mark (search snippet, abstract only, not opened) forward. State a source's example as an example, never as its rule. Drop any claim with no URL.
- Show contradictions between agents; never merge them into a middle.
- For tier 3 and 4, write the synthesis to `<report folder>/<project>/YYYYMMDD-<slug>.md` in the report structure of the agent, Confidence section included, with Method naming the tier, the agent count, and the rounds.
- For tier 3 and 4, then dispatch one `counsel:citation-checker` with the synthesis path and `<synthesis>-audit.md` as the audit path. Deliver its `-checked` copy. At tier 2, run the checker only when the user asks.
- When the task also asks you to decide (for example "research these five and pick one"), invoke `opinion` on the synthesis.

Reply with the answer, the confidence, the biggest gap, and the report path. Never paste a full report into the reply.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| A dispatch is denied for a missing `Confirmed:` line | Run Step 2; never write the line without the user's answer. |
| A web call is denied past the tier's cap for the agent | The hook's ceiling, a plugin option per tier (10, 40, 15 and 15 by default; `/config` changes it). Take what the agent returns; split the facet in the gap round. |
| Agents return overlapping findings | Tighten each Boundaries line; the gap round may re-dispatch only the overlapping facet. |
| Agent hit its call cap with a thin report | Split the facet in the gap round; never raise the cap. |
| `counsel:research-agent` is not found | The plugin is not installed; follow `references/hosts.md`. |
| Citation-checker marks most claims `unverifiable` | The sources are paywalled or blocked; say so in the synthesis and lower its confidence. |

## References

- `references/hosts.md`: hosts with no subagents (claude.ai and Desktop chat), native Research tools, plain-search fallback. Open when the agent is missing or the host runs no subagents.
- `references/chrome.md`: the Claude in Chrome method. Open only when the user asks for claude.ai's Research toggle.
- `references/troubleshooting.md`: Chrome connection and login failures.

## See Also

- opinion: sibling; invoke after research completes to decide among the findings. It is a skill, not a slash command.
- brainstorm: sibling; works an open idea into a plan and calls research for facts.
- workflow-authoring: related; load before writing the tier 4 Workflow script.
