---
name: update-sources
description: Refresh the smithy skills (create-skill, create-agent) from current Claude Code, Anthropic, and OpenAI documentation. Read-only agents fetch each source and report what changed, this session integrates the changed facts in place without changing any skill's headings, files, or name, and the result is left unstaged and uncommitted for review. A maintainer command of this repository, never shipped in a plugin. Use only when the user types /update-sources, optionally naming one skill or one source group.
disable-model-invocation: true
argument-hint: "[create-skill | create-agent | claude-code | anthropic | openai] [--dry-run]"
metadata:
  author: Tanner O'Rourke
  version: 0.1.0
---

# Update sources

This command ends with the smithy skills restating what their sources now say, every skill keeping the shape it had, and the edits sitting unstaged in the working tree for the user to review. The run is done when `scripts/shape.py check` exits 0 and the report lists every applied and held finding.

## Critical

- **Never commit.** Run only read-only git commands (`status`, `diff`, `log`, `rev-parse`). Never `add`, `commit`, `stash`, `restore`, `checkout`, `switch`, `reset`, or `push`. The user reviews and commits.
- **Delegates read; this session writes.** The `source-reader` agents (this repository's `.claude/agents/source-reader.md`) fetch and compare. Only this session edits a file, and only after it has checked the finding.
- **Keep the shape.** Change facts inside existing sentences, rows, and sections. Never add, rename, reorder, or remove a heading in a `SKILL.md`, never create or delete a file, and never edit `scripts/` or `assets/`. `scripts/shape.py` enforces this and the no-commit rule.

## 1. Locate the checkout

Run `git rev-parse --show-toplevel` from the working directory. The result is `ROOT` when `ROOT/.claude/skills/update-sources/sources.json` exists; otherwise ask the user for the path to the `toolkit` checkout. Set `PLUGIN=ROOT/plugins/smithy`, `SKILL=ROOT/.claude/skills/update-sources`, and `RUN` to a new directory from `mktemp -d`.

Run `git -C ROOT status --porcelain -- plugins/smithy .claude/skills/update-sources`. Any output means uncommitted work the refresh would mix with; stop and ask the user to commit or set it aside.

## 2. Snapshot

```bash
python3 SKILL/scripts/shape.py snapshot ROOT PLUGIN > RUN/before.json
```

Pass condition: the file exists and holds a `head` value.

## 3. Select sources

Read `sources.json`. Each entry names a source's `id`, `group`, `url`, the subject it `governs`, and the files it `feeds`, relative to `PLUGIN`.

| Argument | Sources run |
| --- | --- |
| none | every entry |
| a skill name | entries whose `feeds` include a path under that skill |
| a group name | entries in that group |
| `--dry-run` | the same selection; stop after step 5 and report without editing |

## 4. Dispatch the readers

Dispatch one `source-reader` agent per selected group, all in one message so they run in parallel. Give each its group name and its entries with every `feeds` path made absolute. The agent file holds the comparison rules and the return contract; restate neither.

An agent that returns no `json` block is re-dispatched once with the same brief. A second failure marks its group unreachable in the report.

## 5. Triage the findings

Check every finding before it is applied:

1. Confirm the `current` text occurs verbatim in `file` (`grep -F`). A miss means the reader misquoted; drop the finding and count it in the report.
2. Re-fetch the source and find the `quote` for any finding that changes a number, a frontmatter rule, a path, or a line under `## Critical`. A quote that is not on the page drops the finding.
3. Hold, never apply, a finding that:
   - conflicts with another source's finding on the same fact,
   - needs a new heading, a new file, or a change to `scripts/` or `assets/` (a stale field list in `validate_skill.py` is held with the proposed list),
   - falls in a `## See Also` section or contradicts a `## Critical` rule,
   - changes a frontmatter `name`.

## 6. Integrate

Invoke `squire:use-voice` before the first edit; skill files are executor / instruct. Apply each surviving finding with the Edit tool:

| Kind | Edit |
| --- | --- |
| changed | Replace the stale fact inside its sentence or row; keep the surrounding words. |
| new | Add a sentence or a table row to the section the finding names. In a `SKILL.md`, add it only when it changes what the reader does; otherwise add it to the `references/` file that section links to. |
| removed | Delete the sentence or row. When a numbered step depends on it, hold the finding instead. |

- State an OpenAI fact as Codex's or the Agents SDK's, never as Claude Code's.
- A new row in create-agent's evidence file (`PLUGIN/skills/create-agent/references/evidence.md`) keeps the table's columns, carries a grade from that file's Grades table, and dates its source by month and year.
- Edit a `description` only to correct a fact a finding proved stale, and name that fact in the report.
- Raise the patch number of `metadata.version` once in each `SKILL.md` whose skill folder changed.

Then set `checked` to today's date on every source read, and replace `url` on every source reported `moved`.

## 7. Check

```bash
python3 SKILL/scripts/shape.py check ROOT PLUGIN RUN/before.json
python3 PLUGIN/skills/create-skill/scripts/validate_skill.py PLUGIN/skills/SKILL_NAME   # each changed skill
claude plugin validate --strict PLUGIN
```

An `ERROR` line from `shape.py` names the file and the rule. Undo that edit by hand with the Edit tool and run the check again. Pass condition: all three commands exit 0.

## 8. Report

Report in this order:

1. **Applied**: a table of file, section, the change in a few words, and the source `id`.
2. **Held**: each held finding with why it was held and the text it proposes, for the user to decide.
3. **Dropped and unreachable**: the count of misquoted findings, and each source that could not be read.
4. The last line of `shape.py check`, then: review with `git diff -- plugins/smithy .claude/skills/update-sources`; nothing is staged or committed. Raise `version` in `PLUGIN/.claude-plugin/plugin.json` when committing, or installs from a marketplace keep the old copy.

## Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| A docs page returns 403 or an empty body | Fetch its `.md` variant where the site serves one; otherwise mark it unreachable. Never substitute a different source. |
| `shape.py` reports `HEAD moved` or `the git index changed` | Something committed or staged during the run. Stop and report it; never reset. |
| `shape.py` reports a file changed outside the skills folder | Another process edited the checkout. Stop and report the path. |
| A finding's file is not under `PLUGIN/skills/` | The manifest's `feeds` path is stale. Hold the finding and report the path. |

## See Also

- squire:use-voice: related; governs the prose of every edit this command makes.
- create-skill: sibling; owns the skill contract the check step validates against.
- create-agent: sibling; one of the two skills this command refreshes.
- counsel:research: related; for a question the sources do not settle.
