# Evidence

Every row was collected in October 2026 from the report *State of the Art in Autonomous Plan-to-Implementation Coding Agents*, an unpublished research report this skill's author did not write; no public copy exists to link. A row that names a model, a benchmark score, a speed, or a price goes stale first: quote it in a brief marked "not refreshed", and refresh it with the `counsel:research` skill before the user builds on it.

## Grades

Quote a number only with its grade.

| Grade | What it is | How to quote it |
| --- | --- | --- |
| study | Measured in a published paper or benchmark study | With the paper's name |
| vendor | Reported by a vendor about its own system, in its own harness | As directional, with the vendor named. Never compare two vendors' numbers |
| analogy | Measured outside coding | As support for the structure of a decision, never as a coding measurement |
| secondary | The source report cites a write-up of the result and no primary source | With that caveat, or find the primary source first |
| inference | Reasoned by this skill from the rows around it, with no direct measurement | As a judgment |

## Shape and write coherence (steps 3, 4, 5)

| Finding | Source | Grade |
| --- | --- | --- |
| Multi-agent systems "work best today when writes stay single-threaded and the additional agents contribute intelligence rather than actions." The patterns that work: a clean-context reviewer, escalation to a stronger model, and a manager that spawns child agents and merges their results. | Cognition, [Multi-Agents: What's Actually Working](https://cognition.com/blog/multi-agents-working), April 2026 | vendor |
| "Actions carry implicit decisions," and conflicting ones produce bad results. Parallel writers with no shared context fork on style, edge cases, and interfaces. | Cognition, same post | vendor |
| Every multi-agent variant degraded sequential reasoning tasks, by 39 to 70%. Independent agents amplified errors 17.2x, and centralized orchestration held that to 4.4x. Centralized coordination gained 80.8% on parallelizable tasks. Coordination returns turned negative once the single-agent baseline passed about 45%. 180 configurations. | Kim et al., [Towards a Science of Scaling Agent Systems](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/), arXiv 2512.08296 | analogy: four agentic benchmarks, none specific to coding |
| Across 1,600+ traces from 7 frameworks, multi-agent failures split into specification issues 41.8%, inter-agent misalignment 36.9%, and verification failures 21.3%. Most are design failures. Verifier agents in those systems ran "superficial" checks. | MAST taxonomy, Why Do Multi-Agent LLM Systems Fail?, through a [write-up](https://futureagi.substack.com/p/why-do-multi-agent-llm-systems-fail) | study, secondary |
| 16 parallel agents, about 2,000 sessions, and $20,000 of API spend produced a 100k-line C compiler in Rust that builds Linux 6.9. The parallelism came from a harness that compiled most of the kernel with GCC and a random subset with the agents' compiler, which gave each agent a different failing unit. | Anthropic, [Building a C compiler](https://www.anthropic.com/engineering/building-c-compiler?hl=en-US) | vendor |
| Planners, workers, and a judge per cycle ran close to a week and wrote over 1M lines across 1,000 files on trillions of tokens. Flat self-coordination with locks collapsed: 20 agents gave the throughput of 2 to 3. Optimistic concurrency beat locks, flat hierarchies made agents risk-averse, an integrator role became a bottleneck and was removed, and prompts mattered more than the harness. A migration of +266K and -193K lines passed CI and "still needs careful review." | Cursor, [Scaling long-running autonomous coding](https://cursor.com/blog/scaling-agents), January 2026 | vendor. The browser built in this run drew public criticism for build failures |
| A multi-agent research system used about 15x the tokens of chat, against about 4x for a single agent. Token usage explained 80% of the performance variance on BrowseComp. | Anthropic research system, through a [write-up](https://www.augmentcode.com/guides/multi-agent-cost-compounding) | vendor, analogy, secondary |
| A fixed localize, repair, validate pipeline with no agent loop resolved 32.0% of SWE-bench Lite at $0.70 per issue on GPT-4o in 2024. It is the cost floor a loop has to beat. | [Agentless](https://arxiv.org/abs/2407.01489) | study |

## Done-check and verification (steps 2, 8)

| Finding | Source | Grade |
| --- | --- | --- |
| A reviewer in a clean context caught an average of 2 bugs per agent-written PR, about 58% of them severe, and worked best with no shared prior context. Findings went back through the writer, which filtered them against user intent; that filter prevented loops and scope creep. | Cognition, Multi-Agents: What's Actually Working | vendor |
| Under strengthened tests, SWE-bench Verified scores fell an average of 14.56 points (the top agent from 78.80% to 62.20%), and 19.78% of the top 30 agents' "solved" patches (2,184 of 11,041) were semantically wrong. | SWE-ABS, Yu et al., arXiv 2603.00520 | study |
| "Write extremely high quality tests," because agents optimize whatever the verifier measures. | Carlini on the C compiler run, through [The Register](https://www.theregister.com/2026/02/09/claude_opus_46_compiler/) | vendor, secondary |
| Agents marked features done without verifying them until end-to-end browser tests were required. The harness tells agents it is "unacceptable to remove or edit tests" and lets them change a `passes` field alone. | Anthropic, [Effective harnesses for long-running agents](https://anthropic.com/engineering/effective-harnesses-for-long-running-agents) | vendor |
| A Stop hook blocks turn completion until checks pass. "The agent doing the work isn't the one grading it." | Anthropic, [Claude Code best practices](https://www.anthropic.com/engineering/claude-code-best-practices) | vendor |
| SWE-bench Verified read 97.00% on one leaderboard in September 2026. Leaderboards disagree with each other and carry self-reported entries. The benchmark no longer separates the top systems. | [vals.ai](https://www.vals.ai/benchmarks/swebench) | study, self-reported entries |

## Durable state (step 7)

| Finding | Source | Grade |
| --- | --- | --- |
| A `feature_list.json` of 200+ features that all start at `"passes": false`, a progress file, `init.sh`, a git commit per feature, one feature per session, and a smoke test at session start fixed premature victory, half-built features, and untested completions. JSON, because models corrupt it less than Markdown. Orienting from the progress file and the git log saves tokens every session. "Compaction isn't sufficient." | Anthropic, Effective harnesses for long-running agents | vendor |
| About 1M lines across about 1,500 PRs with no hand-written code, steered by an instruction file of about 100 lines used as "a map, not a manual" over layered docs. | OpenAI, [Harness engineering](https://openai.com/index/harness-engineering/) | vendor |
| Spec-driven tools turn a plan into requirements, a design, and a task list with stable IDs, parallel markers, and exact file paths. Their costs: the spec drifts from the code, overhead of 1 to 3+ hours per feature by one vendor's estimate, and agents rewriting Markdown specs. | [Kiro docs](https://kiro.dev/docs/specs/); a [vendor comparison](https://www.augmentcode.com/tools/best-spec-driven-development-tools) | vendor |

## Context and tokens (step 6)

| Finding | Source | Grade |
| --- | --- | --- |
| Agentic coding used about 1000x the tokens of code chat and code reasoning, driven by input tokens. Runs of the same task varied by up to 30x. Accuracy peaked at intermediate spend. Models forecast their own token use poorly. 8 models, OpenHands on SWE-bench Verified. | Bai et al., [How Do AI Agents Spend Your Money?](https://www.microsoft.com/en-us/research/publication/how-do-ai-agents-spend-your-money-analyzing-and-predicting-token-consumption-in-agentic-coding-tasks/), arXiv 2604.22750 | study |
| Read operations were 76.1% of tokens on one model and 67.5% on another. | [SWE-Pruner](https://arxiv.org/pdf/2601.16746) | study |
| Clearing stale tool results past a threshold cut tokens 84% on a 100-turn eval, with +29% performance alone and +39% combined with a memory tool. | Anthropic, [Managing context](https://claude.com/blog/context-management) | vendor, analogy: a web-search eval |
| Stable content first (system prompt, tools, instruction file) and volatile content last keeps the prompt cache. Server-side context editing preserves the cached prefix; client-side stripping breaks it. | A [GitHub issue](https://github.com/NousResearch/hermes-agent/issues/526) describing the API | secondary |
| Over-trimming a subagent's context to save tokens causes incoherent output. | Cognition's first principle, through a [write-up](https://valdemird.com/learn/agentic-systems/multi-agent/) | vendor, secondary |
| Active compression cut tokens 22.7% at equal accuracy on 5 hard instances. One instance rose 110%. | [Focus](https://arxiv.org/pdf/2601.07190) | study, 5 instances |
| The detail of a task specification shifts token consumption. | Uncited in the source report | unverified |

## Escalation (step 9)

| Finding | Source | Grade |
| --- | --- | --- |
| Agents sought clarification in 1 to 2% of cases. | Dialogue SWE-Bench, arXiv 2606.13995 | study |
| Models struggle to tell a well-specified task from an underspecified one. When they do interact, performance rises up to 74% over non-interactive runs. | [Ambig-SWE](https://arxiv.org/pdf/2502.13069), ICLR 2026 | study |
| A scaffold that separates detecting underspecification from executing reached 69.40% on underspecified tasks against 70.80% with the full spec, and asked more on harder tasks. | [Ask or Assume?](https://arxiv.org/abs/2603.26233) | study |
| A subagent writing a message to its manager for relay to other agents "doesn't happen by default." | Cognition, Multi-Agents: What's Actually Working | vendor |

## Models (step 10)

| Finding | Source | Grade |
| --- | --- | --- |
| Sonnet with an Opus advisor scored 2.7 points higher on SWE-bench Multilingual at 11.9% lower cost per task. Haiku with an Opus advisor trailed Sonnet alone by 29% at 85% lower cost. | Anthropic advisor tool `advisor_20260301`, [The advisor strategy](https://claude.com/blog/the-advisor-strategy) | vendor |
| Escalation to a "smart friend" works as a capability router between frontier models and works less well from a weak model up to a strong one. A fast executor "was not good enough at being the primary model." Cognition calls this a training problem. | Cognition, Multi-Agents: What's Actually Working | vendor |
| Fast executors reach 950 tokens per second at 50.4% on SWE-Bench Pro. A fast-apply model reaches about 1000 tokens per second by using the original file as a speculative draft. | Cognition, [SWE-1.6](https://cognition.com/blog/swe-1-6); Fireworks, [Cursor Fast Apply](https://fireworks.ai/blog/cursor) | vendor |
| Models suit roles differently: one planned better than a coding-tuned sibling, and another "tends to stop earlier and take shortcuts." | Cursor, Scaling long-running autonomous coding | vendor |
| Scores for RL-trained executors are reported inside each vendor's harness, some on private benchmarks, and the vendors flag reward hacking. | Cursor, [Composer 2 technical report](https://arxiv.org/abs/2603.24477) and [Composer 2.5](https://cursor.com/blog/composer-2-5) | vendor |

## Rules this skill inferred

No source measured these. Each follows from the rows above or resolves a conflict between two of them, and most surfaced in functional tests of this skill on 2026-11-12. Quote each as a judgment.

| Rule in `SKILL.md` | Reasoned from |
| --- | --- |
| The four rungs of step 3 and the condition for taking each | The fixed-pipeline cost floor, the scaling study, and the token multiple of multi-agent runs |
| A role with no judgment in it is a script (the opening, step 4) | The same cost floor: a model call that decides nothing buys nothing |
| Gates block and reviewers advise (step 8) | Two findings that conflict as written: the writer filters reviewer findings, and the agent that did the work never grades it |
| Whatever runs the gate sets the status, or re-checks a status the worker set (step 8) | One harness lets the worker flip its own pass field, while the reference architecture sets status on a green gate alone |
| A worker may raise an event, and every failure also has a trigger outside the worker (Critical, step 9) | The source assigns the decision to ask to a detector outside the executor, yet its own event table has workers raising two of the six events |
| A missing check that can be written is the first unit of work, written by another agent and shown to fail (step 2) | "Write extremely high quality tests," and the strengthened-test result |
| A gate counts a check that did not run as a failure, and a worker that finds a check wrong raises an event (steps 8, 9) | A worker barred from editing its check needs a route for a wrong one, and a skipped check passes silently |
| A pilot measures the rung when no run is possible before the build (step 3) | Run-to-run variance of up to 30x makes an argued estimate weak |
| Units own runtime resources as well as paths (step 5) | A shared database or port makes a deterministic check flaky |
| Each preventive mechanism is paired with a check after the fact (step 11) | A hook on the edit tools sees no write made through the shell |
| The held-out check is built by withholding checks from workers; with no labels, the human gates first and the change rate is the measure (step 12) | The strengthened-test result |

## Open problems

A design never depends on one of these. Where it comes close, the brief names the fallback.

| Unsolved | Fallback |
| --- | --- |
| A cheap model knowing when to escalate | Triggers with thresholds, raised from outside the executor |
| One sibling's discovery reaching the others without flooding their contexts | Route the discovery through the orchestrator's decision log |
| Coherent parallel writers with no deterministic check, as in taste-heavy product code | Serialize the writes |
| Predicting cost before execution | A per-task budget whose overrun is an escalation |
| Benchmark validity | A held-out check of your own, stronger than the one the agent ran against |

## Outside this evidence

The report measures agents that write code from a plan. It is silent on the topics below. Where a design turns on one, mark that part of the brief `inference` and offer the user a `counsel:research` run.

- Tool design: which tools an agent gets and how their output is shaped, beyond truncation and symbol-level reads.
- The wording of an agent's own prompt.
- Long-lived assistants that carry memory across weeks.
- Work with no executable check: writing, research synthesis, advice.
- Untrusted input: text the agent reads that an outsider controls, such as an email, a web page, or a tool result.
- Actions that cannot be undone, past a single approval gate: staged rollout of autonomy, dry runs, a kill switch.
- Runs with no human present: what drives the loop, and how long a parked unit waits.
- Secret and credential handling.
- Multi-agent scaling measured on coding itself. The scaling study is `analogy` grade.

## Flaws in the source report

- Its summary credits the 67 to 76% read share to Bai et al. Its body credits SWE-Pruner, and the row above follows the body.
- It cites a figure of 59.4% of tokens spent in the review phase of one multi-agent framework to a paper on a different subject. No row carries it.
- The MAST percentages, the 15x token figure, the prompt-cache rule, and the over-trimming principle are cited through write-ups. Each row is marked `secondary`.
