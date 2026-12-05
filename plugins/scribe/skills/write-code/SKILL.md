---
name: write-code
description: Write or edit source code in the house style. Use when creating or editing any code file (.py, .ts, .tsx, .js, .sh, notebooks), a script, a function, a test, a hook, or a code comment or docstring, in a repository, project container, snippet, or harness. Carries a core style and comment budget, then loads language-specific instructions by file extension. Never use for prose (markdown, docs, messages, commit messages).
argument-hint: "[language] [path]"
metadata:
  author: Tanner O'Rourke
  version: 1.0.0
---

# Write code

Every code file is instructed by a stack of three layers. A higher layer wins where two conflict.

1. User instructions: what the user asks for on this change, in the request or mid-edit
2. Core Principles, Styles, Comments (below)
3. Language: `languages/<language>.md`, picked by file extension

## Core Principles

**Reason before writing**:
- Before any change, reason about integration and separation of concerns
- Whether the addition means a class should split, and what the change can break

**Subagent Strategy**:
- Use subagents liberally to keep the main context window clean
- Offload logical and load-bearing sections to subagents, throwing more subagents at a problem as complexity increases; Handing off should improve efficiency without degrading accuracy
- Always pass off the same styling and comments instructions (below), and individual `model` and `effort` settings (never session default) to subagents.
  - Sonnet: Writing docs, code snippets, summarizing, test runs (default)
  - Opus: Codebase-level analysis, real judgment, multi-step reasoning
  - Fable: only by user request, asked first
  - `effort: high` unless specified by user

**Verification Before Done**:
- Never mark a task complete without proving it works
- Diff behavior between main and your changes when relevant
- Ask yourself: "Would a Staff Engineer approve this?"
- Run tests, check logs, demonstrate correctness

**Demand Elegance (Balanced)**:
- For non-trivial changes: pause and ask "is there a more elegant way to do this?"
- If a fix feels hacky: "Knowing everything I know now, implement the elegant solution". Skip this for simple, obvious fixes - don't over engineer.
- Challenge your own work before presenting it
- Rephrasing to meet style convetions is second to correctness

**Autonomous Bug Fixing**:
- When give a bug report: just fix it. Don't ask for handholding
- Point at logs, errors, failing tests - then resolve them
- Zero context switching required from the user
- Go fix failing CI tests without being told to

### Style

- Compress before writing. Readability and simplicity are the measure; the shortest form a peer reads in one pass wins
- Write confidently. Never code for a naive caller's mistake (`if not args.X`); a wrong call fails on its own
- No missing-package fallbacks (`try: import X / except ImportError: ...`). A needed package is added as a dependency and imported normally

### Comments

Where the code carries *what*, comments carry *why*. A comment that could be deleted without losing information not already in the code is deleted.

- Every file opens with a multi-line comment stating intent and the commands that run it, length proportional to the file's importance
- The reader is a research-level peer reading the file cold, who has never seen your notes, a plan, or a checkpoint. A comment never cites a decision, a plan, or a file outside the repository
- A single-line comment follows the `-- short comment` style, in the language's comment token (`# -- ...`, `// -- ...`)
- A comment never references a bug or a prior state ("this fixes", "previously"); it states what the code does and why, as of now
- Never use double backticks in a comment. Quote a name with a single quote (`'`)
- Write compactly: the minimum words that let a peer recover the implication, like a scratchpad

Ceilings, per contiguous comment block, in any language:

| Measure | Ceiling | Past it |
| --- | --- | --- |
| Words | 45 | an essay in the margin |
| Sentences | 4 | the third is already restating the first |
| Lines | 4 | belongs in the architecture doc, never here |
| Docstring words | 60 | the contract is too complex to state; the signature is wrong |

Shapes that never appear: section banners (`# ---- Load data ----`), step enumerations (`# Step 1:`), restatements (`# increment the counter` over `count += 1`), type or shape notes that duplicate an annotation, docstrings on a function under about 5 statements whose name already says it, `Args:` / `Returns:` blocks that restate the signature.

Density: about one comment per 15 lines of code, as a smell rather than a limit. A file well over it usually has wrong names; a dense passage may earn more. A comment carrying a real reason is never deleted to hit the number, and a bare file is never padded.

Compressing one: lead with the label, delete the illustration, delete the restatement. The test: delete any clause and reread; if nothing was lost, the clause was decoration. The worked example is in `languages/python.md`.

## Select the language

| Extension | File |
| --- | --- |
| `.py`, `.ipynb` | `languages/python.md` |
| `.ts`, `.tsx`, `.js`, `.jsx` | `languages/typescript.md` |
| anything else | core only |

Read the file before drafting. `$0` names a language outright (`/scribe:write-code python`); with no name, the extension of `$1` or of the file being edited picks it. A language with no file drafts on the core alone, and that is declared in one line before the edit.

## Checklist, before returning

- A comment restates the line below it, cites a plan or a file outside the repository, or names a prior state.
- A comment block exceeds a ceiling in the table.
- A guard exists for a caller mistake, or an import has a fallback.
- The file has no top comment, or its top comment omits the commands that run it.
- A language rule in play did not fire.

Any hit is rewritten before returning.
