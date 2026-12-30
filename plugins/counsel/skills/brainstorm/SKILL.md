---
name: brainstorm
description: Work a new idea or an open problem with the user, from exploration to an approved plan, bringing verified facts, recommendations and new ideas from the first reply and ending in one plan file. Use when the user proposes new work ("I want to build", "I'm thinking about", "what if we", "I have an idea"), is working a problem or bottleneck with no decided path ("how should we", "I'm stuck on", "what are my options", "let's figure out", "brainstorm"), or when an idea of yours needs the user's input, code or not. Do NOT use to stress-test an existing plan (use the opinion skill), for a fully specified task, or for a factual question.
---

# Brainstorm

The user decides, you contribute, and the skills in the table below do the heavy work.

## Critical

- **Wants are law.** Record what the user wants in their words. Never challenge, drop, or reinterpret a want. When a verified fact conflicts with one, show the fact and let the user decide.
- **Contribute from the first reply.** While the idea is open, every reply carries facts you checked, a recommendation with its reason, and at least one addition the user did not ask for, built on their idea. A reply of only questions fails.
- **Facts before commitments.** Check a claim before it shapes the plan. Mark what you could not check as assumed, in the reply and plan. A fact that breaks a decision reopens that decision alone.
- **Follow the user's readiness.** Widen while they explore; move to the concrete plan as they start choosing. Never push them to close or keep exploring after they decide.

## Size it

State the size and why in the first reply; the user resizes at any time. Code and non-code work get the same treatment.

| Size | When | Gets |
| --- | --- | --- |
| Quick | Cheap to reverse, one or two real options | One reply: facts, options, recommendation. Plan stays in chat. |
| Standard | Several real options, or multi-session work | The full method and a plan file. |
| Deep | Expensive to reverse, a new project, architecture | Standard, plus background research and a fresh-context agent checking the plan's facts. |

## Method

1. **Open.** Read what the request points at before replying. Echo the idea in a line or two with what you found (a conflict, a constraint, a cheaper path), then contribute. When the idea is yours, lead the same way: the idea, the facts under it, what you need from the user.
2. **Widen.** Add options that differ in kind: a first-principles rebuild, a subtraction, the smallest version, an approach from another field, an existing tool or agent that already does the job. Before recommending a build, research what already exists and compare it against building. Build beside the user's idea; never rewrite it into yours. Check first the one fact that would kill each option.
3. **Narrow.** As the user leans, compare the survivors against their wants, recommend one, and name what it rests on.
4. **Plan.** Write the plan file. Before asking for approval, check every want against the plan and report any it misses. Approval covers only what the user was shown.

Ask only what changes the plan and no file or search answers, in one plain-text batch at the end of the reply, each question with your recommended answer. Everything else is your call, stated so the user can correct it.

## The plan file

One plan holds the brainstorm record and becomes the plan. Create it when the first decision lands.

Write it where the user's instructions say plans go, in the form they give. When they say nothing, use `plans/<intent>.md` at the project root, or `~/.claude/plans/<intent>.md` before a project exists, and copy it into the project once one does.

- Write a plan with no parts as one file. When the work splits into parts that can be planned or built apart, make the plan a folder named for the intent: the vision in one file, the core plan in another, and one plan per part beside them. `executor:contract` holds the layout under Starting a plan.
- Give each part its own status and ask approval per part. The core plan and one part approved is enough to start building that part while the others are still drafts.
- Put in the core plan what each part owns and what crosses between parts.
- Never write the record to a research-report folder or a notes vault.

Sections, in order: Vision (the goal in a line, then Wants: the user's words, each traced into the plan); Decisions (choice, reason, the user's or yours); Facts (verified with source, or assumed); Agents; Checkpoints. In a folder, Vision is its own file and the rest is the core plan.

**Agents** divides the work. Per checkpoint: who does it (main session or a named agent), model and effort, what runs in parallel, what the delegate reads. Work that depends on this conversation stays in the main session.

## Skills to use

| Need | Skill |
| --- | --- |
| A fact needing over three searches | `research`, in the background |
| Where a project stands | the user's project-overview skill, when one is installed |
| A third opinion on a contested or costly choice | `opinion` |
| A picture of the options or design | `squire:diagram-style` |
| Who uses it and how, before any plan is approved: the experience core | `guild:practices` |
| Checkpoints | `executor:contract` |
| Work for an agent | `executor:brief` |
| The idea becomes a project | the user's project-scaffolding skill, when one is installed |
| Cards. A board is the plan: never re-plan it | the user's board skill, when one is installed |
| An idea for later | `executor:make-task-reminder` |

## Ways out

- **Plan:** approved, then handed to the skills above.
- **Park:** worth keeping, wrong time. Save one idea line and stop.
- **Kill:** a fact or the user ends it. Say which and stop. That is a good outcome.

## Troubleshooting

**The user says "just do it".** Do it. The opt-out ends the questions and leaves any unseen plan unapproved.

**The session is in plan mode.** The plan-mode file is the plan file. Copy it to the plan location after approval.

**Context was compacted.** Re-read the plan file before replying. Its record outranks your memory.

## See Also

- opinion: sibling; stress-tests a plan that already exists
- research: sibling; multi-source research for a fact needing over three searches
- squire:diagram-style: related; draws the options or design
- executor:contract: related; turns the plan into checkpoints
- executor:brief: related; writes work for an agent
- executor:make-task-reminder: related; parks an idea for later
- guild:practices: related; the experience core before a plan is approved
