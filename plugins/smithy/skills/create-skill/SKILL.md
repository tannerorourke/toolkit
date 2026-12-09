---
name: create-skill
description: Author, review, and repair Agent Skills (SKILL.md folders) for Claude Code, Claude.ai, and the API. Use when asked to create a new skill, turn a repeated workflow or prompt into a skill, write or fix a SKILL.md, tune a description that undertriggers or overtriggers, review an existing skill, or decide whether something should be a skill, command, hook, or script. Also use when a skill fails to load or its instructions are being ignored. Do NOT use merely because another skill is being invoked or executed; this skill builds skills, it does not run them. Do NOT use to design an agent or subagent (use the create-agent skill).
metadata:
  author: Tanner O'Rourke
  version: 1.1.0
  source: The Complete Guide to Building Skills for Claude (Anthropic, Jan 2026)
---

# Skill creator

A skill is a folder that teaches a repeatable workflow once instead of re-explaining it every conversation. This skill covers authoring one, validating it, testing it, and fixing it when it misbehaves.

## Critical

- The file is named exactly `SKILL.md`. Case-sensitive, no variations.
- The folder is kebab-case, and `name` in the frontmatter matches the folder exactly.
- The `description` must state **what** the skill does *and* **when** to use it. This is the only part always in context, so it is the only part that decides whether the skill ever loads.
- No angle brackets (`<` `>`) anywhere in frontmatter. Frontmatter lands in the system prompt, so this is an injection guard.
- No `README.md` inside a skill folder.
- Never name a skill with `claude` or `anthropic` in it. Both are reserved.

## Where skills live

| Scope | Path |
| --- | --- |
| Global, this machine | `~/.claude/skills/<name>/` |
| Project-local | `<project>/.claude/skills/<name>/` |
| Claude.ai | zip the folder, upload under Settings > Capabilities > Skills |
| Plugin | `<plugin>/skills/<name>/`, on every surface that installs the plugin |

Default to global for anything that spans projects (writing standards, research method, document contracts) and project-local for anything that encodes one repository's structure. A project-local skill ships with its repository, so it never references a path or a record outside that repository. A global or plugin skill references nothing outside its own folder except what the user's instructions name.

### Surfaces and personal values

Build for every surface unless the request names one. Surfaces differ in what they run:

| Surface | Runs |
| --- | --- |
| Claude Code | skills, agents, hooks, scripts, local MCP servers, plugin options |
| Cowork | skills, agents, hooks, and local MCP servers in a session on the user's computer; plugin options undocumented |
| claude.ai and Claude Desktop chat | skills, commands and remote MCP connectors; agents, hooks and local servers are skipped; plugin options undocumented |

Never put a personal value in a shipped file, since an update replaces it. Place each by who reads it:

- **A location or convention** (where plans or figures go): defer to the user's instructions, which reach every surface, and state the default for when they say nothing.
- **A plain value a hook or script reads** (a cap, a folder a hook fences): a plugin option, `userConfig` in `plugin.json`. Skill and agent text read it through the `user_config` substitution, hooks through `CLAUDE_PLUGIN_OPTION_<KEY>`. Give it a default that works untouched and name that default in the skill for hosts that leave it unsubstituted. Claude Code asks for every option when the plugin is enabled, so keep them few.
- **A fact about the machine** (an install path): detect it, with an environment variable to override.
- **Structured state a script keeps** (maps, lists, records): a file under `~/.claude/`, which only Claude Code reaches.

## Step 0: confirm a skill is the right primitive

| Reach for | When |
| --- | --- |
| Plain prompt | One-off. Cheapest, keeps full context. |
| **Skill** | Reusable behavior or knowledge, loaded only when relevant. |
| Command | The user, not the model, decides when it fires. |
| Hook | Must fire every time, deterministically, no judgment. |
| Script | No judgment at all: a lookup or fixed transform. |
| Agent | The work needs its own context, tool set, or model. Design it with the `create-agent` skill. |

Something that must fire every single time is a hook, not a skill. Something with no judgment in it is a script the skill can call.

## Step 0.5: place it among its siblings

List the target skills directory and read every sibling's description before writing a line. Decide which relation applies, and say which:

| Relation | When | What it produces |
| --- | --- | --- |
| Extend the sibling | The material is the sibling's own domain with a case it lacks | An edit to the sibling, no new folder |
| Sibling with negative triggers | Same surface, different trigger; both must fire on their own turf | A new skill, a `Do NOT use for` clause in both descriptions naming the other, and a bullet in both `## See Also` sections |
| Child of a parent | A parent already carries the shared rules; the new skill owns one doc type or workflow under it | A new skill whose first line declares its cell and what it adds, invokes the parent explicitly in its body, and ends with `## See Also` |
| Reference file inside an existing skill | The material has no trigger of its own; it is consulted while another skill runs | A file under that skill's `references/`, linked from its `SKILL.md` |
| Replace | The sibling is stale and the new skill covers it | The new skill, the sibling's folder removed, and every reference updated |

The `## See Also` convention: every skill ends on this section, with one bullet per related skill and each skill named once. The parent comes first, as `- parent-name: parent skill; apply first, this skill adds [x]`. Every other related skill follows: each sibling named in a negative trigger, and each skill the body hands work to. Write `- skill-name: sibling; [what it owns or when to go there]` for a skill in the same directory, and `related;` in place of `sibling;` for one that ships with a plugin or the host. A skill with no related skill omits the section. The parent holds every rule two or more children share; a child never restates one. `squire:use-voice` is the parent of every prose skill.

## Step 1: pin two or three use cases

Before writing anything, write down two or three concrete cases in this shape:

```
Use Case: Sprint planning
Trigger: "help me plan this sprint" / "create sprint tasks"
Steps:   fetch project status -> analyze velocity -> propose priority -> create tasks
Result:  fully planned sprint with tasks created
```

Then answer: what does the user want to accomplish, what multi-step work does it need, which tools are involved, and what domain knowledge should be baked in so the user never has to supply it.

If these cases cannot be written concretely, the skill is not ready to write. That is the most common reason a finished skill turns out vague.

## Step 2: write the frontmatter

Minimum viable:

```yaml
---
name: your-skill-name
description: What it does. Use when the user asks to [specific phrases].
---
```

Optional fields: `disable-model-invocation: true` (a skill only the user invokes), `license` (open source), `compatibility` (environment requirements, 1 to 500 chars), `allowed-tools` (restrict tool access), `metadata` (any custom keys; `author`, `version`, `source` are useful).

**The description is the whole trigger contract.** Structure it as *what it does* + *when to use it* + *key capabilities*, under 1024 characters, using phrases the user would actually type. Name file types, tool names, and proper nouns; technical keywords carry most of the matching weight.

| Good | Why |
| --- | --- |
| `Analyzes Figma design files and generates developer handoff documentation. Use when user uploads .fig files, asks for "design specs", "component documentation", or "design-to-code handoff".` | Specific, names file types and phrasings |
| `Manages Linear project workflows including sprint planning, task creation, and status tracking. Use when user mentions "sprint", "Linear tasks", or asks to "create tickets".` | Trigger phrases quoted verbatim |

| Bad | Why |
| --- | --- |
| `Helps with projects.` | Matches nothing |
| `Creates sophisticated multi-page documentation systems.` | No trigger conditions |
| `Implements the Project entity model with hierarchical relationships.` | Internal vocabulary, no user phrasing |

If the skill has close siblings, add the negative trigger now rather than after it starts firing on their turf: `Do NOT use for [adjacent case] (use the [sibling] skill instead).`

## Step 3: write the body

Start from `assets/SKILL-template.md`. Keep it under 5000 words. Invoke `squire:use-voice` before writing the body; a `SKILL.md` is executor / instruct, and a skill that will be re-read after compaction stays under 5KB.

Order matters: critical rules at the top, then instructions in execution order, then examples, then troubleshooting, then references, and `## See Also` last. Anything the model must not miss goes near the top under an explicit heading, and load-bearing rules are worth repeating.

Be specific enough to act on:

| Bad | Good |
| --- | --- |
| `Validate the data before proceeding.` | ``Run `python scripts/validate.py --input {filename}`. Common failures: missing required fields (add to CSV), invalid dates (use YYYY-MM-DD).`` |
| `Make sure to validate things properly` | `CRITICAL: before calling create_project, verify the name is non-empty, at least one member is assigned, and the start date is not in the past.` |

Include the error paths. A skill with no troubleshooting section fails silently the first time reality diverges.

For structural shapes (sequential workflow, multi-source coordination, iterative refinement, context-aware selection, domain-specific intelligence) and the category taxonomy, see `references/patterns.md`.

## Step 4: bundle files, and use progressive disclosure

Three levels load in order, and the point is that later levels cost nothing until needed:

1. **Frontmatter** - always in context. Just enough to decide relevance.
2. **`SKILL.md` body** - loads when the skill matches.
3. **Bundled files** - load only when the body points at them.

```
your-skill-name/
├── SKILL.md          # required
├── scripts/          # optional: executable code
├── references/       # optional: docs loaded on demand
└── assets/           # optional: templates, fonts, icons used in output
```

Keep `SKILL.md` to the core procedure and push depth into `references/`, linking each file with a line on what it holds and when to open it. An unreferenced bundled file will never be read.

**Bundle a script for anything critical.** Code is deterministic; language interpretation is not. A validation the skill describes gets followed most of the time; a validation the skill runs gets followed every time.

## Step 5: validate

```bash
python3 scripts/validate_skill.py path/to/skill-folder   # from this skill's folder
```

`scripts/validate_skill.py` checks the mechanical rules that prose gets wrong: folder and `name` kebab-case and agreement, exact `SKILL.md` spelling, frontmatter delimiters, description length and trigger phrasing, forbidden angle brackets, reserved words, stray `README.md`, body word count, dead links to bundled files, and orphaned bundled files. Exit code 1 means errors.

Run it after every edit to a skill, including edits to skills this one did not create.

## Step 6: test

Full protocol in `references/testing.md`. The short version:

1. **Build backwards from one success.** Iterate on a single hard instance of the task in a normal conversation until it works, then extract the winning approach into the skill. Faster signal than writing from imagination.
2. **Triggering tests.** 10 to 20 queries in three groups: obvious, paraphrased in the user's own words, and should-not-trigger. The paraphrase group is where real problems show up.
3. **Functional tests.** Given/when/then, including one forced error to prove the error path exists.
4. **Baseline comparison.** Same task with and without the skill; compare turns, failed calls, tokens. If the columns match, it is documentation, not a skill.

Cheap diagnostic with no test set: in a fresh session ask *"When would you use the [name] skill?"* The reply is the description working as intended, and its gaps are the description's gaps.

## Step 7: register and iterate

After the skill is written, add its trigger to the skills table the user's instructions keep, so it is discoverable to a human reader as well as to the model. With no table, skip this.

Skills are living documents. Signals and their fixes:

| Signal | Fix |
| --- | --- |
| Does not load; keeps needing manual invocation | Add detail and technical keywords to the description |
| Loads on irrelevant queries | Add negative triggers, narrow the scope, name the sibling skill |
| Loads but instructions ignored or results inconsistent | Tighten the instructions, add error handling, move critical checks into a script |

When a real edge case surfaces in use, bring the transcript back and revise the skill against it rather than working around it in the moment. Full symptom-to-cause table in `references/troubleshooting.md`.

## Reviewing someone else's skill

Same order, cheapest checks first: run `scripts/validate_skill.py`, then read the description alone and predict what it will and will not trigger on, then read the body for buried critical rules, missing error paths, and instructions too vague to act on. Report over/under-triggering risk explicitly, and propose test cases drawn from the skill's own stated purpose.

## See Also

- squire:use-voice: parent skill; apply first, this skill adds the skill contract: frontmatter, sibling placement, body structure, validation, and testing.
- create-agent: sibling; designs an agent or subagent, the model in a loop that loads the skills this one authors.
