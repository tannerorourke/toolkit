# Routing

Where a document goes before any judgment is spent. `scripts/route.py` applies the tables below and prints the stack. The tables are rendered by `scripts/route.py --table` from the routes file and each file's "Routes here" line, so a routing change is made in the routes file and the tables here replaced from that output; the prose below the tables is kept by hand. Globs match the end of the path, as given and after symlinks, so a location is written relative to the folder that anchors it.

These are the tables the plugin ships. With a voice pack in place, `scripts/route.py --table` prints the pack's own.

| Surface | Globs | Routes here | Default voice |
| --- | --- | --- | --- |
| `essay` | no file; the request names it | every essay that is not a research paper: application answers and articles. Research paper text is `surfaces/research-paper.md`. | generalist-evidence |
| `research-paper` | `*.tex` | research paper text, `.tex` files, under a project's `paper/` folder or anywhere else. | peer-verify |
| `outreach` | no file; the request names it | email, LinkedIn, and Slack messages to the user's network; a message, never a file, so the request names it. | move-to-act |

| Voice | Globs | Routes here | Anchor |
| --- | --- | --- | --- |
| `peer-verify` | `*.tex` | research paper text and a project's record of claims. | `voices/peer-verify.md` |
| `generalist-evidence` | reached through a surface or the request | an application answer or a personal essay. | `voices/generalist-evidence.md` |
| `self-decide` | reached through a surface or the request | a note whose reader is the user deciding something. | `voices/self-decide.md` |
| `executor-instruct` | `CLAUDE.md`, `AGENTS.md`, `SKILL.md`, `.claude/rules/*.md`, `.claude/skills/*/*.md`, `.claude/skills/*/*/*.md`, `plugins/*/skills/*/*.md`, `plugins/*/skills/*/*/*.md`, `plugins/*/agents/*.md` | instruction files Claude reads: `CLAUDE.md`, `SKILL.md`, rules, skill references and surfaces. | `voices/executor-instruct.md` |
| `non-technical-instruct` | reached through a surface or the request | setup and environment notes written for the owner of a machine who is not a developer. | `voices/non-technical-instruct.md` |
| `generalist-convict` | reached through a surface or the request | a purpose statement, pitch text, and any answer that will be spoken aloud. | `voices/generalist-convict.md` |
| `move-to-act` | reached through a surface or the request | a message to a person in the user's network; no file, the request names it. | `voices/move-to-act.md` |
| `peer-explain` | reached through a surface or the request | a study note: the reader is a peer, the note's own subject excluded | interpolated, reads `voices/peer-verify.md` |
| `generalist-explain` | `README.md` | a project page and a README inside a repository; the reader is outside the project and has seen none of its private notes. | `voices/generalist-explain.md` |

Voice precedence: a name typed as `$0`, the file's own `voice:` key, the first voice glob that matches, the surface's default voice. Surface precedence: a name typed as `$0`, the first surface glob that matches, then whatever the request or content makes plain. A file nothing matches is unrouted and takes the two questions in `SKILL.md`, and the cell chosen is declared.

## Record

A document records its cell so the next session routes without re-deciding. Uncontracted markdown carries `voice: floor/objective` as the last frontmatter key. A document on a surface carries no `voice:` key; the surface is the record. A message or a non-markdown file gets the same line in conversation before the draft. A `voice:` key the user set is a stronger signal than any location row and stays. Status and channel are never recorded in a file: the contact record carries the status, and the channel follows from where the text goes, so both are read fresh and named in the declared stack line.

## Overrides inside a document

The stack is the core voice of the document. A span whose purpose differs from the document's takes the cell that purpose implies, inferred from the span, never looked up by folder. An override is a one-off, marked by the document's convention, and the core voice resumes after it. An override already present is intent and stays.

| Span | Cell | Marker |
| --- | --- | --- |
| What gets said aloud (an interview answer, a pitch line inside a note) | generalist-convict, for the listener | blockquote |
| A message drafted inside a note | that message's cell, per contact | blockquote or fenced block |
| A quoted source | its own voice, untouched | blockquote with attribution |
| An aside to self inside a document on a surface | self-decide | italic line or blockquote |

Two uncertainties warrant a question before drafting: whether a span should override at all, and how, when the purpose is clear and its cell is not. Ask with the recommended reading first and the alternative named. Everything else is declared and the draft proceeds.

## The voice pack

The plugin ships blank anchors, three general surfaces and a short routes file. Everything personal lives in a voice pack, a folder outside the plugin that an update never touches. Name it in `~/.claude/toolkit/profile.json`:

```json
{"voice_pack": "~/.claude/toolkit/voice"}
```

| In the pack | Holds | Without it |
| --- | --- | --- |
| `routes.json` | the `voices`, `surfaces` and `test` tables: the user's path globs, any surface they add, and the paths `--test` asserts | `routes.example.json` in this skill |
| `voices/<voice>.md` | the "Routes here:" line, then excerpts of the user's own finished writing in that cell | the plugin's blank anchor, and the cell drafts from its rows |
| `surfaces/<surface>.md` | the user's copy of a shipped contract with its `[FILL]` sections written, or a contract of their own | the plugin's surface, when it ships one by that name |

`scripts/route.py` reads each file from the pack first and from the plugin second, so a pack can hold one anchor and nothing else. Start one by copying `routes.example.json` to `<pack>/routes.json`, then run `python3 scripts/route.py --test`; exit 0 passes. A surface the pack's routes name with a `skill` key hands the document to that skill, and this skill does not apply.
