---
name: contract
description: Write, upgrade, or check plan checkpoints as four-field contracts (Inputs, Deliverable, Acceptance, Non-goals). Use when drafting a plan, adding or rewriting a checkpoint, upgrading an old checkpoint to the contract, or checking that a plan's checkpoints are well formed before work starts.
---

# Contract

A checkpoint is a contract: a delegate or a later session can build it from the text alone, and anyone can tell whether it is done.

## Grammar

Inside a plan's checkpoints section, each checkpoint is:

```
#### Checkpoint <N>: <title>

**Inputs:** ...

**Deliverable:** ...

**Acceptance:** clause one; clause two; clause three.

**Non-goals:** ...
```

- The heading is exactly `#### Checkpoint <N>: <title>`. Add ` - COMPLETE` to the end once it is done.
- The four fields appear in that order, each starting its own paragraph with the bold label, each non-empty.
- **Inputs** names what must exist or be read first: files, earlier checkpoints, sections.
- **Deliverable** names what gets created or changed, by path.
- **Acceptance** is clauses separated by `;`. Each clause names an observable: a command or file in a code span, or a count (a number). A clause with neither fails. Split a clause that mixes a checkable part and a vague part.
- **Non-goals** names what this checkpoint deliberately leaves out.
- Once done, a short report may follow Non-goals as further paragraphs (cost, questions, notes).
- A change to a completed checkpoint is a new checkpoint that names what it overrides.

## Runnable clauses

The gate (`${CLAUDE_PLUGIN_ROOT}/scripts/gate.py`) decides two clause shapes without judgment; the verifier judges the rest.

```
**Acceptance:** `$ python3 -m pytest -q`; `src/a.py` exists; `f` documents its return value.
```

- **Command:** a code span starting with `$ ` (dollar, space). The gate runs it in the working dir with a timeout. The clause passes iff every command span in it exits 0, so its text must claim nothing beyond that.
- **Existence:** a clause that is exactly one code span followed by `exists`. The gate checks the path under the working dir.
- Anything else is `not_run` and goes to the verifier, as the third clause above does. A clause like "pytest passes with at least 4 tests" is judgment; split it into a command clause and a counted clause.

## Writing a checkpoint

1. Size it to one commit that can be validated alone.
2. Write Acceptance first. If a clause cannot name a command, file, or count, the checkpoint is not understood yet.
3. Write Deliverable so every path an Acceptance clause names is created by it.
4. Fill Inputs and Non-goals.

Validate inside the checkpoint that builds the thing. A check that can run now in a sandbox, such as a fixture tree, a temp directory, or a test database, is an Acceptance clause of that checkpoint: run it there and move on.

- Give validation its own checkpoint only when the check needs something a sandbox cannot give: the user's judgment on a design, a real device, production data, or money spent.
- Never write a checkpoint that waits on an event outside the plan, such as the next time a feature is used. Fix what that event reveals as a bug when it happens.

## A screen in a plan

A plan states each screen's jobs and the data it shows, and leaves its layout to the design. Name no layout, panel, or tab before a design for it is approved. A build checkpoint for a screen names the approved design's folder under Inputs, as an existence clause such as `` `artifacts/design/outlook/` exists ``; rendering its brief fails while the folder is missing.

## Upgrading an old checkpoint

Map existing prose onto the four fields without dropping content. Keep each statement of intent where it fits; turn vague criteria into observable clauses, and ask the user when the observable is not recoverable from the text.

## Starting a plan

A project's plans form a tree in its plan directory. Name each plan for its intent alone.

- **Leaf.** Write a plan with no subplans as one file, `<intent>.md`. Copy `leaf.template.md` from this skill's directory, then replace the vision, decisions, and example checkpoints.
- **Branch.** Write a plan with subplans as a folder, `<intent>/`. Copy `vision.template.md` to `01 Vision.md` and `core.template.md` to `02 Core.md`. Add `03 Experience.md` for work a person uses. Put each subplan inside the folder as a leaf or a branch, by this same rule. `01 Vision.md` is required in a top-level branch and optional below it.
- **Promotion.** When a leaf gains its first subplan, make the folder, move the leaf's `## Vision` section to `01 Vision.md` and the rest to `02 Core.md`, and edit no text.
- **More than one file.** A plan with no subplans may also be a folder when it holds a long vision, an experience core, a diagram, or a schema. Keep an attachment in its plan's folder.

Keep four keys in the frontmatter of the leaf file or of `02 Core.md`:

| Key | Holds |
| --- | --- |
| `status` | `draft`, `approved`, `building`, or `closed` |
| `goal` | One line |
| `cards` | The board ids that slice this plan |
| `needs` | The ids of plans that must close first |

A plan's id is its path under the plans root without `.md`, a role file, or `closed/`, such as `app/service/api`. Promotion and closing keep it.

- Record the user's approval in the plan's own file, then set `status: approved`. Approval is per plan: build a subplan once it and its parent's `02 Core.md` are approved, while its siblings stay drafts.
- Write in `02 Core.md` what each subplan owns and what crosses between subplans. Change a crossing after a subplan is `building` only through a new checkpoint in the core.
- Close a plan by setting `status: closed`. Move a closed top-level plan to `closed/` in its project folder, and leave a closed subplan inside its open parent.
- Never write the table in a `00 Index.md` by hand. Run the index command the project's instructions name.

Checkpoint numbers are scoped to the file that holds them. A core's checkpoints are the work that belongs to no single subplan.

## Check after every edit

Run the checker on the plan after every edit and fix what it names:

```
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/contract_check.py <plan>.md
```

Failures print one per line, such as `Checkpoint 3: missing Non-goals`. Exit 0 prints `ok: <n> checkpoints`; exit 1 means failures; exit 2 means the file has no checkpoints. `--json` prints the parsed checkpoints. The checker reads markdown only and never runs acceptance commands.
