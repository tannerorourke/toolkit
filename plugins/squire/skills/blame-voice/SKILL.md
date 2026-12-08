---
name: blame-voice
description: Audit a piece of Claude-written prose the user reverted or disliked, classify the fault, and emit one repair to the use-voice skill. Use only when the user types /squire:blame-voice with a file path or pasted span.
disable-model-invocation: true
argument-hint: "[file path or pasted span] [what was wrong]"
---

# Blame voice

Audit a piece of Claude-written prose the user reverted or disliked, classify the fault, and emit one repair to the `use-voice` skill. User-invoked only; never run this on your own initiative, and never edit a rule unprompted.

`U` below is `${CLAUDE_PLUGIN_ROOT}/skills/use-voice`. `PACK` is the user's voice pack, the folder `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/toolkit_profile.py" voice_pack` prints; `U/routing.md` gives its layout. A repair to an anchor, a glob or a surface is written to `PACK`, never to `U`, which a plugin update replaces. When the command prints `None`, stop and offer to start a pack first: a folder, `U/routes.example.json` copied into it as `routes.json`, and the `voice_pack` key set in `~/.claude/toolkit/profile.json`.

1. Read `U/SKILL.md`. Recover the stack the draft was written in: `python3 U/scripts/route.py --path <path>`, the `voice:` key in the file, the surface's declared cell, or the line declared in conversation. The output names the anchor and the surface it read, each by full path. If no stack can be recovered, ask which cell was intended before going further.
2. Enumerate the rules that should have fired: the five invariants, the floor row and the objective row for that cell, and the surface's contract if one was on. Put the reverted span beside the anchor excerpt (the nearest file for an interpolated cell).
3. Classify the fault as exactly one of three:
   - **Wrong cell.** The rules fired and the result is still wrong for this reader or purpose. Owner: the globs under `voices` or `surfaces` in `PACK/routes.json`, or the two questions in `U/SKILL.md`.
   - **Wrong rule.** The cell was right and a row for it produced the fault. Owner: that row. This is the common case. An interpolated cell is thin by construction; the repair may be a new anchored pair rather than a row edit.
   - **Rule not followed.** The cell and rows were right and the draft ignored one. Nothing to edit; redo the draft under the rule and stop.
4. Emit one repair, in exactly one of three forms, with one sentence on why:
   - an edit to one glob in `PACK/routes.json`, one contract line in `PACK/surfaces/<surface>.md` (copy the plugin's surface into the pack first when the pack has none), or one floor row, objective row or invariant in `U/SKILL.md`;
   - a labeled before/after pair appended to `PACK/voices/<voice>.md`, the reverted span as before and the user's version as after, both scrubbed; two pairs per cell at most; a cell with no file gets one, named `<floor>-<objective>.md` and opened by its "Routes here:" line, plus an entry under `voices` in `PACK/routes.json`;
   - a check in `${CLAUDE_PLUGIN_ROOT}/scripts/prose_check.py` plus its matching clause in invariant 5 (Mechanics) of `U/SKILL.md`, when the pattern is mechanical (a regex can name it). Hard when it never has a legitimate use, soft otherwise.
   Never an appended edge-case bullet, never a dated log entry, never a second form alongside the first.
5. Show the repair as a diff and wait for approval. A repair to `U/SKILL.md` or to the hook changes the plugin itself: say so in the diff, and make it in the user's checkout of the plugin's repository when they have one, since an installed copy is replaced on update. On approval apply it, then run `python3 U/scripts/route.py --test`; exit 0 passes. For a hook change, run the hook by hand with a payload containing the pattern and confirm it fires, then one that must not.
6. If the repair touched an invariant or a floor row, run every eval brief the user keeps for this skill and hand the drafts to the user for grading; one objective row changed runs its one brief.

An answer the user gave to a mid-draft question applies to that document only. When the user names it as a new default, that is a prompted edit to a glob in `PACK/routes.json` and does not need this command.

## See Also

- use-voice: parent; the rows, invariants, anchors and surfaces this command repairs
- smithy:create-skill: related; its validator checks a repaired `SKILL.md`
