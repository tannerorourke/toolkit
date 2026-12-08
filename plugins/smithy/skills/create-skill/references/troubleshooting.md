# Troubleshooting

Symptom-first. Each entry names the cause before the fix, because the same symptom has several causes and guessing wastes an iteration.

## The skill never loads

Cause is almost always the description, not the body. The body is invisible until the description wins.

Diagnostic: ask in a fresh session, *"When would you use the [name] skill?"* The answer paraphrases the description back. Whatever is missing from that answer is missing from the description.

Checklist:

- Too generic? "Helps with projects" cannot match anything.
- Does it contain phrases the user would actually type, in their own words rather than the internal vocabulary?
- Does it name file types, tool names, and proper nouns where relevant? Technical keywords carry most of the matching weight.
- Does it state a trigger at all, or only what the skill does?

Fix by adding detail and nuance to the description, especially concrete keywords and technical terms. Add trigger phrasings, do not rewrite into something shorter.

## The skill loads for unrelated queries

Three fixes, in order of how often they work:

1. **Add negative triggers.** `Do NOT use for simple data exploration (use the data-viz skill instead).` Naming the sibling skill is what makes this work; a bare prohibition leaves nowhere for the query to go.
2. **Narrow the scope.** "Processes documents" becomes "Processes PDF legal documents for contract review."
3. **Bound the domain explicitly.** "Use specifically for online payment workflows, not for general financial queries."

Overtriggering is more expensive than it looks: it burns context on every unrelated turn and teaches the user to disable the skill.

## The skill loads but the instructions are not followed

| Cause | Fix |
| --- | --- |
| Too verbose | Cut. Bullets and numbered lists over paragraphs. Move detail to `references/`. |
| Critical instruction buried | Move it to the top. Use a `## Critical` or `## Hard rules` heading. Repeat the load-bearing ones. |
| Ambiguous language | "Validate things properly" is unenforceable. Name the specific checks and their pass conditions. |
| Genuine judgment drift | For anything critical, bundle a script that checks it. Code is deterministic; language interpretation is not. |

The script point is the strongest one available. A validation the skill *describes* is followed most of the time; a validation the skill *runs* is followed every time.

## The skill runs but produces inconsistent results

Run the same request three to five times and compare structurally, not word by word. Divergence in structure means the skill states an outcome but not a procedure. Add the missing step ordering, or add a template in `assets/` and require it.

## Responses feel slow or degraded

Causes, in order:

1. `SKILL.md` too large. Keep it under 5000 words; move reference material out and link it.
2. Everything loaded inline instead of progressively. Bundled files should be linked, not pasted.
3. Too many skills enabled at once. Past roughly 20 to 50, the descriptions alone are a real context cost. Consider consolidating related skills.

## Frontmatter is rejected

| Error | Cause | Fix |
| --- | --- | --- |
| Could not find SKILL.md | Wrong filename case | Rename to exactly `SKILL.md`; confirm with `ls -la` |
| Invalid frontmatter | Missing `---` delimiters, or an unclosed quote | Open and close with `---` on their own lines; balance quotes |
| Invalid skill name | Spaces, capitals, or underscores in `name` | kebab-case only, matching the folder name |
| Rejected name | `claude` or `anthropic` appears in the name | Both are reserved |

Angle brackets anywhere in frontmatter are forbidden. Frontmatter lands in the system prompt, so the restriction is an injection guard, not a style rule.

## Tool calls fail after the skill loads

Isolate before debugging the skill. Ask for the tool directly, without the skill in play. If that fails too, the problem is the connection, the credentials, or the tool name, and editing the skill will not touch it.

Then verify, in order: the server or integration is connected; the credentials are valid and scoped; the tool names in the skill match the current ones exactly, case included.

## The model skips steps it was told not to skip

Explicit encouragement helps ("take the time to do this thoroughly, quality over speed, do not skip validation"), but it works better in the user's prompt than inside `SKILL.md`. Inside the skill, prefer structure: a numbered gate that names its pass condition is harder to skip than a paragraph asking for diligence.
