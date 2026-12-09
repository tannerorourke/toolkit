# toolkit

Claude Code plugins I work with every day. Grouped by subject-matter area to help when invoking (`squire`, `smithy`, ..). The frameworks and techniques used here I regularly re-source from recent research.

| Plugin       | What it gives                                                                                                                                                                                                                                                                                       |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `executor` | Five skills that take a plan from a written contract to a checked result, and five agents to hand the work to. Its hooks run the gate each time an implementer stops, keep the read-only agents to read-only shell commands, and list parked ideas when a session starts.                           |
| `guild`    | One skill `practices` that routes a kind of work to a 'pack' of files describing pack files that govern it: the experience rules every project passes, a design procedure with rules for five media (gui, conversation, output, voice, api), and four review lenses for the critic (brief, code, design, accessibility). |
| `squire` | Four skills for writing: `write-code` (code style and a comment budget), `diagram-style` (a content contract for draw.io diagrams), `use-voice` (picks a voice for any prose by reader and purpose) and `blame-voice` (repairs a voice rule after a draft I reverted). Two hooks check every write: one blocks Python comments past the budget, the other blocks a short list of mechanical prose faults in markdown. |
| `counsel` | Four skills for thinking before building: `brainstorm` (an open idea to an approved plan file), `opinion` (an adversarial read of a plan already on the table), `research` (tiered multi-source research to a cited report, with a research agent and a citation checker) and `summarize-doc` (structured extraction from a long document). |
| `smithy` | Making the tools themselves: `create-skill` (write, validate and repair an Agent Skill) and `create-agent` (reason an agent design through to a brief before building it). |
| `odd-job` | Three skills for running claude in non-standard situations. `run-wsl` helps run memory-heavy ops safely in Windows or Linux/WSL, `monitor-proc` instructs claude to how to monitor an event (code finishing, status updating, etc) through an agent running heartbeats. `ssh` gives Claude instructions to operate in a remote system via explicit user-given credentials. Created with ML workloads in mind. |

> Skills reference *related* skills across the plugins in their footer. The plugins work perfectly fine without all installed.
Each plugin installs alone. A skill that helps another names it with its plugin prefix (`squire:use-voice`, `counsel:research`) and works without it.

## Install

From my plugin index:

```bash
claude plugin marketplace add tannerorourke/plugins
claude plugin install executor@tannerorourke
claude plugin install guild@tannerorourke
claude plugin install squire@tannerorourke
claude plugin install counsel@tannerorourke
claude plugin install smithy@tannerorourke
claude plugin install odd-job@tannerorourke
```

To change the plugins, clone the repository and add the working tree as its own marketplace. An edit is then live in the next session:

```bash
git clone https://github.com/tannerorourke/toolkit
claude plugin marketplace add ./toolkit
claude plugin install executor@toolkit    # and guild, squire, counsel, smithy, odd-job the same way
```

## The loop

A project holds any number of plan files. Each plan holds checkpoints, and each checkpoint is a contract with four fields: Inputs, Deliverable, Acceptance, and Non-goals. The session loads the below skills in order:

| Skill                           | Does                                                                                                                                            |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `executor:contract`           | writes and upgrades checkpoints; `scripts/contract_check.py <plan>.md` checks them                                                            |
| `executor:brief`              | renders one checkpoint into a delegate brief (`scripts/brief.py`, under the profile's token budget, 2,000 by default)                         |
| `executor:verify`             | runs the gate first (`scripts/gate.py`, on the implementer's SubagentStop), then the `verifier` agent on the clauses the gate could not run |
| `executor:close`              | writes the run's trace to `<traces_dir>/<project>/<run_id>.json` (`scripts/close.py`)                                                       |
| `executor:make-task-reminder` | captures a passing thought as one ledger line (`scripts/thoughts.py`)                                                                         |
| `guild:practices`            | routes a practice, such as a gui or a conversation, to the pack files that govern it                                                            |

## Agents

| Agent           | Model  | Does                                                                         |
| --------------- | ------ | ---------------------------------------------------------------------------- |
| `surveyor`    | Haiku  | reads files to answer a question in the brief, and changes nothing           |
| `implementer` | Sonnet | makes the changes a brief specifies and runs its acceptance commands         |
| `verifier`    | Sonnet | judges the acceptance clauses with read-only tools and test or lint commands |
| `critic`      | Opus   | reviews one artifact through one lens and returns ranked findings            |
| `designer`    | Opus   | designs one unit of a product's experience from a brief                      |

None of them can spawn another agent.

## Profile

The profile holds machine-specific values: the trace directory, the thought ledger, the test commands a verifier may run, the brief's token budget, a model per agent role that overrides the table above, and `engine_url`, a reserved key for a memory service's address that no script reads (`null` by default). The real copy lives at `~/.claude/toolkit/profile.json`; set `TOOLKIT_PROFILE` to use another path. Any missing key falls back to `plugins/executor/profile.example.json`.

```
python3 plugins/executor/scripts/toolkit_profile.py            # whole resolved profile
python3 plugins/executor/scripts/toolkit_profile.py traces_dir # one value
```

Two more keys belong to `squire`, with defaults in `plugins/squire/profile.example.json`:

| Key                     | Default  | Does                                                                                                                       |
| ----------------------- | -------- | -------------------------------------------------------------------------------------------------------------------------- |
| `comment_check_roots` | `[]`   | folders whose Python files the comment hook checks; an empty list checks every path                                        |
| `voice_pack`          | `null` | a folder holding your own writing excerpts, surfaces and path globs for `use-voice`, read before the plugin's blank ones |

A plugin update replaces every file inside the plugin, so nothing personal is kept there. Six skills read a `references/profile.md` for values that differ by person or machine (where plans live, the memory cap, where draw.io is installed). Put your own copy at `~/.claude/toolkit/profiles/<skill>.md` and the skill reads it in place of the shipped one. The skills are `create-skill`, `brainstorm`, `summarize-doc`, `run-wsl`, `ssh` and `diagram-style`.

`research` takes its settings as plugin options instead: Claude Code asks for them when `counsel` is enabled, and `/config` changes them later. They are the report folder (`~/research-reports` by default, one subfolder per project) and the search-and-fetch cap per tier (10, 40, 15 and 15). Pick a report folder with no `CLAUDE.md` in it or above it, because Claude Code loads those files into any research agent that writes there, beside the untrusted web text it reads.

`use-voice` ships with blank anchors: it drafts from its rules until you give it passages of your own writing. `plugins/squire/skills/use-voice/routing.md` shows how to lay out a voice pack.

## Requirements

Python 3.11+ with `jsonschema` for `executor`. The other plugins' scripts use the standard library and bash. `diagram-style` needs draw.io Desktop for image export, and `odd-job` expects `systemd-run` and `tmux` where a job runs.

## License

MIT, in `LICENSE`.
