# Research-paper surface

Routes here: research paper text, `.tex` files, under a project's `paper/` folder or anywhere else.

Cell: peer / verify. This surface adds what the paper owes before a word is drafted, the register, the section contract, the LaTeX mechanics, and the venue constraints. The register read off the user's own paper and the exemplars to read before drafting a section are personal, and they live in the voice pack's copy of this file.

## Before drafting anything

- The existing draft is the source of truth for register and structure; match it before extending it.
- Read the project's record of claims, where it keeps one. Every sentence carries the epistemic status the record has established, never a stronger one. A sentence that wants more waits for the record to move.
- Confirm the venue: page limit, abstract rules, checklist, anonymization. The constraints below cover NeurIPS; another venue's lines join the same list the first time it is used.
- Every number comes from an analysis script, never from memory. Name the script in a LaTeX comment beside the number (`% analysis/headline_effect.py`), so a regenerated figure and its sentence stay in step.

## Register

[FILL] The per-section register (how the abstract, the introduction, the lessons and the conclusion open and close) is read off the user's own finished paper and written into the voice pack's copy of this file. The rules below hold for every paper:

- State the negative or surprising result first and name its mechanism; description without mechanism is not done.
- Report every headline effect under every scoring or analysis choice that could move it, and say which choice moves it. A result that survives only one scorer is a property of the scorer.
- Keep instructive design errors in the paper, in first person, with the inference pattern that made them persuasive at the time.
- Name a claim by what it says. A claim id such as `C1c` is a join key and stays out of running prose; the paper carries no such numbering.

## Section contract

Reading order, and what each section must leave the reader holding:

| Section | Leaves the reader with |
| --- | --- |
| Abstract | The verdict, every headline number with its interval, the one choice that moves each, the mechanism |
| Introduction | The claims the literature has established (cited), the gap, what was built, the verdict, the contributions by section |
| Related work | Each cluster of prior work as a claim with what it left open; never a list of titles |
| Method | Enough to reproduce from this section alone: model, data, splits, token, layers, metric, seeds, scoring rules fixed before the result |
| Results | The headline effect first, under every scoring choice, in one table with intervals; a negative result stated as a result |
| Construct validity or diagnostics | The checks that would catch the paper fooling itself, each with its number and what it rules out |
| Lessons | One aphorism per lesson, with its evidence and the check that would have caught it |
| Limitations | What was not shown, named; the alternative explanations not ruled out; the scale and model range the claim covers |
| Conclusion | The finding restated with its numbers, why the attractive intuition fails for a reason that generalizes, the successor question |
| Reproducibility | What regenerates every figure and table, and the one exception, named |

A venue that forbids a section (no Lessons at NeurIPS) gets its aphorisms folded into the Discussion as bold-labeled paragraphs; the content never drops.

## LaTeX mechanics

- Numbers carry their interval inline, `0.71 [0.65, 0.77]`, and the scoring choice beside them.
- A caption states the finding, never the axes: "A longer context removes the effect" rather than "Accuracy by context length".
- `\citep` for a parenthetical source, `\citet` when the authors are the subject of the sentence; never mixed in one sentence.
- Invariant 5 of `SKILL.md` applies to `.tex` prose even though `prose_check.py` reads only markdown: no `---` em dash in running text, the true statement in place of its contrast.
- Macros for every repeated number (`\headlineauc`), so one regeneration updates every mention.
- Size figures and tables as fractions of `\linewidth`, and keep a macro that exists only in one venue's style file (`\shorttitle` in `arxiv.sty`) out of the body. The body then compiles under any venue's style, and a venue change edits the preamble alone.

## Venue constraints

NeurIPS 2026, read from the venue's `neurips_2026.tex` and `checklist.tex`; another venue's lines join this list the first time it is used.

- Nine content pages including figures; acknowledgments, references, the checklist, and appendices do not count. An over-limit paper is not reviewed.
- Abstract: one paragraph, 10pt, indented half an inch each side; no stated word limit.
- The style file is mandatory and untouched; the submission build anonymizes and adds line numbers; own prior work is cited in third person; acknowledgments are omitted until camera-ready. A preprint uses the `preprint` option and never names the venue it went to.
- The appendix has no page limit, and the paper stands alone without it: a critical experiment behind a main claim belongs in the body.
- The checklist is required and sits after references and appendix: fifteen items (Claims, Limitations, Theory, Open access, Experimental details, Statistical significance, Compute, Code of ethics, Broader impacts, Safeguards, Licenses, New assets, Crowdsourcing, IRB, Declaration of LLM usage), each answered Yes, No, or NA with a one- or two-sentence justification, a Yes pointing to its section. Reviewers are told that a No is not grounds for rejection and that honesty about limitations is not penalized. The Claims item requires the abstract and introduction to state assumptions and limitations and to match how far the results generalize.

## Exemplars

[FILL] Keep a short table of published papers in the voice pack's copy of this file, each with the one thing to read it for (an abstract that ties every number to a baseline, a limitations section that opens on what was not established). Read the one that matches the section being drafted.

## Mandatory checks before finalizing

- Check any sentence describing the project's status or a submission against the project's own record.
- Re-confirm the venue length and the anonymization rule.
- Run the checklist in `SKILL.md`. The verify row: conclusion first, every headline effect under every scoring choice that could move it, errors in first person, a close on what would falsify.

## When the usual path does not apply

**The claim you want to make is stronger than the project's evidence supports.** The evidence wins. Weaken the sentence to the established status, or update the record of claims first if the evidence moved. The paper never runs ahead of the record.

**A number has no script behind it.** Regenerate it or drop it. A number typed from memory is the error class the Lessons section exists to document.

**The draft and the record disagree.** The record is right until the user says otherwise; name the disagreement in conversation before drafting around it.
