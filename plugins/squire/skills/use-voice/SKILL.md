---
name: use-voice
description: Write in a variety of voices. Use when creating or editing any user/agent-authored file, message, or blurb, including (but not limited to) markdown notes, research findings, essays, documentation, README.md, CLAUDE.md, or speaking on the user's behalf (email, text, LinkedIn post/outreach). Never used to write code, commit messages or resume text. Instructs a core voice, then matches file path patterns and surface (essay, research-paper, outreach, and any a voice pack adds) for additional instructions. Name outright using /squire:use-voice [voice|surface] [path].
argument-hint: "[voice|surface] [path]"
metadata:
  author: Tanner O'Rourke
  version: 5.0.0
---

# Use voice

Every piece of prose is instructed by a stack of four layers. A higher layer wins where two conflict.

1. User instructions: what the user asks for on this piece, in the request or mid-draft.
2. Core voice: the invariants below, on in every piece.
3. Surface: the contract for the kind of document, `surfaces/<surface>.md`.
4. Voice: the reader cell, `<floor>-<objective>`, with its status and channel modifiers.

## Core voice (invariants)

1. State what is true in full sentences, never in clipped declaratives or fluff. If you verified a file runs, write "I verified the file runs.", never "Verified. No errors." or "Your change stands: file.py runs as expected".
2. Use names, numbers, versions, and paths to support evidence.
3. Each sentence adds what the last did not. An entailment stands once. The true statement takes the place of its contrast. A section ends on its last new fact.
4. Date a reference only when the date serves a later reader. A document that will be updated is written for a reader at an unknown date: dated facts and standing rules, shaped for simple additions.
5. Mechanics, blocking in every final draft: clauses join with a comma, a colon, a semicolon, or a new sentence, never an em dash; the true thing stands in place of its contrast, so `not X, but Y` becomes `Y`; italics use single asterisks (`*text*`), never underscores. Reported beside a blocking finding, never alone: a sentence opening on `So`; `which means` or `this means` bridging to an entailment; a first sentence that restates its heading; an `In summary` or `Overall` paragraph; a prior-state reference (`previously`, `formerly`) that serves no later reader. Code fences, code spans, math, URLs, and link targets are exempt. A line is never truncated to fit a width. The plugin's `prose_check.py` hook blocks the first three on write.

The invariants govern prose Claude writes. A quoted source keeps its own text. An anchor excerpt is read as a model, so it carries none of the banned mechanics.

## Voices

A voice is a reader cell, `<floor>-<objective>`. Floor describes what the reader can be trusted to know, and sets the explanation budget. Objective instructs what the reader does next, and sets person, structure, opening, and close.

| Floor | Rule |
| --- | --- |
| self | Define nothing the reader carries. A label coined in a document is not carried: outside that document it names its thing first. Leave `[FILL]` where a fact is pending. A judgment is one first-person line. |
| executor | Define a term once when a wrong reading causes a wrong action. A thing the reader has not met is named by what it does (`an agent for in-depth overviews`), never as `the <label>`. Paths absolute. Every step names its pass condition. |
| peer | Define only the terms the document introduces. Every claim carries its mechanism or its number. |
| generalist | Define every domain term at first use, in or before that sentence. A plain-language description precedes a technical argument. One idea per sentence, under 25 words. |
| non-technical | Why before how. A plain-language description precedes every mechanism, with one analogy per new mechanism. The risk of a step before the step. Sentences under 20 words. |

| Objective | Rule |
| --- | --- |
| decide | First person. Facts in bullets and tables, judgments in prose. Open on the judgment; close on the open question or the deciding number. |
| instruct | Imperative: a rule is a command to the reader (`Pass model on every Agent call`), never a fact about the world (`Every Agent call passes model`), which reads as governed elsewhere. Number steps only where order matters. Open on what the reader has when done; close on the pass condition. |
| explain | Mechanism before optimization, problem before solution, vanilla before variant. Open on the base the reader has; close on the open question. |
| evidence | First person. Committed opening, choices as evidence, one turn, a generalizing close. |
| verify | Conclusion first, then support. Every headline effect under every scoring choice that could move it. Errors in first person. Close on what would falsify. |
| convict | First person. A term the speaker commits to is named, never glossed, at any floor. Each belief with the action that proved it, where the length allows one. Open on the commitment; close resolved, never trailing. |
| move-to-act | Addressed second person. Substance first, one ask, readable on a phone. Close on the next action or "no reply needed". |

### Anchors

Eight cells carry an anchor, `voices/<voice>.md`. These are excerpts of the user's own writing that provide the rhythm the rows alone do not, opened by the line that says what routes there. The plugin ships every anchor blank: the user's excerpts, surfaces and path globs live in a voice pack, a folder the profile key `voice_pack` names, and `scripts/route.py` reads the pack before the plugin's own files. The anchor is read last, right before drafting, for register and rhythm; no content is taken from it. An anchor holding `[FILL]` is waiting for its excerpt, and that cell drafts from its rows. Any other cell is interpolated from its two rows and reads the nearest anchor the script names, for its floor features only.

### Status and channel

Two modifiers refine a cell when the request or the contact record sets them; unset, neither applies. Status is the reader's standing relative to the writer. Channel is where the words land.

| Status | Rule |
| --- | --- |
| recruiter | Roles, titles, and dates exact. The ask fits what the reader can do: forward, schedule, confirm. Technical mechanism in at most one clause. |
| senior | Open on the judgment and its evidence. No deference phrases. A question names the specific thing it asks about. |
| peer | Shared terms in shorthand. The ask is a trade, with what the writer offers named. |

| Channel | Rule |
| --- | --- |
| written | The default; the rows above apply unchanged. |
| spoken | One breath per sentence. No lists, parentheticals, or citations. Numbers rounded to what is sayable. The close is a line that can be said. |
| phone | Under 120 words. The ask visible without scrolling. At most one link. No headings. |

## Select the stack

The core is always on. The rest is resolved in this order; `${CLAUDE_SKILL_DIR}/scripts/route.py` does the deterministic part and prints the files to read.

1. **Named.** `$0` names a voice or a surface; a literal `$0` means none was typed. Run `python3 "${CLAUDE_SKILL_DIR}/scripts/route.py" --pick "$0" --path "$1"`, the path when there is one.
2. **Routed.** For a file with no name given, run `python3 "${CLAUDE_SKILL_DIR}/scripts/route.py" --path "<path>"`. The voice comes from the file's own `voice:` key, then the location rows, then the surface's default; the surface comes from the location rows. The output is the stack: the surface, then the anchor, then the tweak line.
3. **Inferred.** A surface the request or the content makes plain stacks on even when the path routed elsewhere: "this is an essay" in a scratch file, a message drafted inside a note, a company note under a project folder. Surfaces: `surfaces/essay.md`, `surfaces/research-paper.md`, `surfaces/outreach.md`, and any the voice pack adds. A message to a person is the outreach surface.
4. **Unrouted.** With no voice from any of the above, answer two questions independently. Floor: pick a domain term; if the reader would look it up, the floor is lower. Objective: what does the reader do next (choose, execute, understand, judge, check, believe, reply)? Signals, in precedence: the request naming a reader or purpose; the document's own text when editing (person, what it leaves unexplained, what it ends on); the nearest anchor. A tie goes to the anchored cell. A guess is never silent: it is declared or asked.
5. **Status and channel.** Read the status off the contact record or the request. Read the channel off where the text goes: a LinkedIn or text message is phone, an interview answer or pitch is spoken.
6. **Tweaks.** What the user asks for on this piece is layer 1 and supersedes all, for this piece only. A tweak named as a new default is a prompted edit to the rows, never a memory.

Declare the stack in one line before drafting (`voice=self-decide surface=project-doc`, with `status=` and `channel=` when set). `routing.md` holds the location tables, how a document records its cell, and how a span inside one document overrides it.

## Switching voices

It is common that a file uses multiple voices. For example, an outreach message drafted between two company notes is move-to-act under outreach, and the next note is self-decide again. a note written mid-essay is a note.

Each piece in a session carries its own stack, re-selected when the piece changes and never carried over. The switch is declared in one line, and the prior stack resumes unannounced when the interruption ends. A span inside one document is an override, marked by that document's convention, never a switch. The stack is named on top of the conversation's own cues so the record survives the session.

## Checklist, before returning

- A verdict lacks its evidence; a quantitative claim lacks its number.
- The first sentence restates the prompt or heading, or announces what follows.
- A clause restates the prior one; `so` or `which means` bridges to an entailment; an objection nobody raised; a closing summary.
- A prior-state reference or a date that serves no later reader.
- A sentence re-signals, re-justifies, or defends an earlier one; comparative hedging; stacked qualifiers.
- The stack was not declared or recorded; an override is unmarked.
- A floor, objective, status, or channel rule in play did not fire; a surface's contract was skipped; a tweak was dropped.

Any hit is rewritten before returning.

## Repairs

A draft the user reverts or rewrites goes through `/squire:blame-voice`, which classifies the fault (wrong cell, wrong rule, rule not followed) and emits one repair: a row in the tables above, an invariant, a glob in the routes file, a contract line in a surface, or a before/after pair in the cell's anchor. 

Never edit a rule unprompted; suggest the command. After a repair to an invariant or a floor row, regrade every cell on the eval briefs the user keeps.

## See Also

- blame-voice: sibling; classifies a reverted draft and emits one repair to this skill
- write-code: sibling; code, comments and docstrings, which this skill never writes
