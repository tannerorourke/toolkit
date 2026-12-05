# Reference architecture: plan-to-implementation coding agent

One worked instance of the design sequence, for an agent that turns an approved plan into merged code. Start a coding agent's brief from it and record where the design differs. For another domain, read it as an example of a filled brief and copy nothing without checking the premise in the transfer table of `SKILL.md`.

The shape: one orchestrator owns state and turns the plan into a machine-checkable spec and task graph. Read-only subagents explore and review in clean contexts. Parallel writers run where a deterministic check partitions the work. A cheap fast executor carries most of the token volume and escalates to a stronger advisor, then to the human, through typed events.

## Pipeline

1. **Spec compiler.** The strongest model, one shot. It converts the plan into three artifacts:
   - requirements in EARS form ("When [trigger], the [system] shall [response]"), with each acceptance criterion written as an executable check wherever one is possible;
   - a design that freezes interfaces and contracts up front, since these are the decisions workers would otherwise make separately;
   - `tasks.json`, a dependency graph of component tasks. Each node carries `owner_paths`, `depends_on`, `verify_cmd`, `budget_tokens`, and `status`.

   Run the underspecification detector here and batch every ambiguity into one question set for the human. Spec time is the cheapest place to resolve one.
2. **Orchestrator.** The single state owner. It schedules ready nodes and holds the progress log, the decision log, and the contracts. No other agent changes the spec, the contracts, or the task graph.
3. **Workers.** One per ready component, each in its own git worktree, with write access limited to `owner_paths` by a hook.
   - Model: a fast executor with the advisor available under a use cap.
   - Parallelism: across nodes with disjoint paths and their own checks. A sequential chain runs in one worker.
   - Context: fresh per task. The input is the task node, the contract slice it touches, a repo map, and the decision log.
4. **Verification ladder, per task.** Typecheck and lint on every edit, then the task's `verify_cmd`, then the completion gate, then a clean-context reviewer that sees the diff alone, then the merge to an integration branch, then the full suite with end-to-end checks. `status` becomes `passes` on a green gate and by no other route: whatever runs the gate sets it. Tests are write-protected for workers, and a hash of each test file confirms it after the fact.
5. **Token controls.**
   - stable cached prefixes;
   - server-side context editing;
   - compaction at thresholds;
   - symbol-level and repo-map reads in place of whole-file reads;
   - diff edits applied by a fast-apply model;
   - truncated tool output;
   - a token budget per task, with an overrun raised as an escalation. Run-to-run variance reaches 30x, and a budget catches a runaway loop cheaply.

## Escalation events

Typed events are appended to `blockers.jsonl`, which the orchestrator consumes. An escalation is never a free-text aside in a transcript.

A worker may append any event. Five of the six also have a trigger outside the worker: the spec-time detector, the hook on an out-of-path write, the gate's failure counter, the budget counter, and the approval gate. `DISCOVERY` is the one a worker alone can see, and the full suite on the integration branch backs it.

| Event | Trigger | Route | Worker behavior |
| --- | --- | --- | --- |
| `SPEC_GAP` | The detector flags a missing or contradictory requirement, or an acceptance criterion that cannot be tested | Orchestrator, then the human in a batch | Park the task and continue other ready nodes |
| `CONTRACT_CHANGE_NEEDED` | The worker must alter a frozen interface or touch a path outside `owner_paths` | Orchestrator, which decides, updates the contract, and notifies dependents | Stop writing and propose a diff to the contract |
| `VERIFY_STUCK` | The same gate fails N times, or K iterations pass with no change in test results | Advisor first, then orchestrator | Attach the failing output and the hypotheses tried |
| `BUDGET_EXCEEDED` | Tokens or wall-clock pass the task budget | Orchestrator, which re-plans or splits the node | Commit a checkpoint and write a progress note |
| `DISCOVERY` | A finding invalidates a sibling's assumption, such as an API that behaves differently than specified | Orchestrator, which broadcasts through the decision log | Continue when the finding is non-blocking |
| `RISK` | A security, data-loss, or destructive operation, or a dependency or licence change | The human, at an approval gate | Block the operation |

Every event carries `task_id`, `severity`, `evidence` (the command and a hash of its output), the options considered, a recommended default, and `blocking`. A non-blocking event proceeds on the recommended default and is logged for the human to review later, which keeps the run autonomous and every assumption auditable.

Set N and K per project from a pilot run. The source report gives no values.

With no human present, a blocking event parks its task until one returns, the run continues on other ready nodes, and a `RISK` operation is denied.

## Model allocation

| Role | Model |
| --- | --- |
| Spec compilation, orchestration, review | Strongest available |
| Workers | Fast executor |
| `VERIFY_STUCK` | Advisor on a stronger model |
| Sub-tasks where models differ, such as debugging against test-writing | Routed across vendors by strength |

## Measures

- resolved tasks per dollar
- wall-clock
- escalation precision and recall: asked when needed, against needless asks
- post-merge defect rate from a held-out, stronger test suite

## Where each decision lands in Claude Code

These are the mechanisms as the source report recorded them in October 2026. Confirm each against the Claude Code docs before building on it.

| Decision | Mechanism |
| --- | --- |
| A subagent with a narrow scope | A definition file under `.claude/agents/` with a tool allowlist |
| A read-only explorer or reviewer | An allowlist with no write tools |
| A helper that needs the writer's context | A fork, which inherits the parent's context and its model |
| An advisor on a stronger model | Through the API, the advisor tool. In Claude Code a fork cannot change model: use a fresh subagent on the stronger model with a handoff of the task, the diff, the failing output, and the hypotheses tried |
| An isolated parallel writer | `isolation: "worktree"` |
| Owned paths | A PreToolUse hook on the edit tools, plus a diff against `owner_paths` after the fact. The hook alone sees no write made through the shell |
| Static checks on every edit | A PostToolUse hook |
| The completion gate | A Stop hook. For a subagent, the owner runs the gate itself when the subagent returns |
| Approval for a risky operation | A PermissionRequest hook |
| One change split across many units | `/batch`, which fans out to 5 to 30 worktree-isolated subagents |
| A lead with teammates, a shared task list, and messaging | Agent teams. Experimental, and with no worktree isolation: partition by file ownership |
