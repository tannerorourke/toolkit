#!/usr/bin/env python3
"""
comment_check.py -- PostToolUse hook blocking over-verbose comments in Python.

Registered by this plugin's hooks.json on Edit|Write|NotebookEdit. Checks every
.py path, or only paths under the profile's comment_check_roots when that list
is non-empty.

    echo '{"session_id": "s", "tool_input": {"file_path": "/abs/a.py"}}' | python3 comment_check.py

Scans the file just written and grades what it finds:

  hard  blocks. Comment block over MAX_WORDS, MAX_SENTENCES, or
        MAX_BLOCK_LINES. Docstring over DOC_MAX_WORDS, or on a function under
        DOCSTRING_MIN statements. Banner, step enumeration, or a comment whose
        tokens are already in the line below it.
  soft  reported alongside a hard finding, never blocks alone. Comment density
        between MAX_RATIO and DENSITY_HARD.

Density is soft because a file may legitimately carry many comments; only
DENSITY_HARD blocks on its own. MIN_LINES exempts short files from the density
check alone, not from the per-comment ceilings.

The edit has landed by the time this fires, so a block returns the findings to
Claude and the file is rewritten in place. Capped at MAX_BLOCKS per file per
session, counted in STATE_DIR/<session_id>.json.

Ceilings are in skills/write-code/SKILL.md and the worked rewrite in its
languages/python.md.
"""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import toolkit_profile as profile  # noqa: E402

WORKED_EXAMPLE = HERE.parent / "skills/write-code/languages/python.md"

MAX_WORDS = 45         # -- words in one contiguous # block
MAX_SENTENCES = 4      # -- by then the third usually restates the first
MAX_BLOCK_LINES = 4    # -- longer belongs in an architecture doc
DOC_MAX_WORDS = 60     # -- docstrings buy more room, not unlimited

MAX_RATIO = 0.25       # -- advisory: comment lines / code lines
DENSITY_HARD = 0.40    # -- density blocks on its own only past here
MIN_LINES = 40         # -- density only; the ratio is noise in a short file
DOCSTRING_MIN = 5      # -- statements before a docstring earns its place
MAX_BLOCKS = 2         # -- per file, per session

STATE_DIR = Path("/tmp/claude-comment-check")

# -- a divider is punctuation instead of content, or punctuation wrapping a
#    label. `# --- prose` is the house `# --` style with a stray dash, not a banner.
BANNER = re.compile(r"^\s*#\s*[-=*~#_]{4,}\s*$"
                    r"|^\s*#\s*[-=*~#_]{3,}[^-=*~#_].*[-=*~#_]{3,}\s*$")
STEP = re.compile(r"^\s*#\s*(step\s*\d|\d\s*[.)])", re.I)
SENTENCE = re.compile(r"[.!?](?:\s|$)")
ABBREV = re.compile(r"\b(?:e\.g|i\.e|etc|vs|cf|approx|fig|eq|ref|no)\.", re.I)
WORD = re.compile(r"[a-z_][a-z0-9_]*")
STOPWORDS = {"the", "a", "an", "to", "of", "for", "and", "then", "this", "that",
             "we", "it", "is", "in", "on", "with", "from", "now", "here"}


def tokens(text: str) -> set[str]:
    return {w for w in WORD.findall(text.lower()) if w not in STOPWORDS and len(w) > 2}


def prose(text: str) -> str:
    return re.sub(r"^\s*#+\s*(?:--\s*)?", "", text, flags=re.M)


def sentences(text: str) -> int:
    return len(SENTENCE.findall(ABBREV.sub("", text)))


def comment_blocks(lines: list[str]) -> list[tuple[int, list[str]]]:
    # -- contiguous runs of whole-line comments, as (1-indexed start, lines)
    blocks, run, start = [], [], 0
    for i, line in enumerate(lines):
        if line.strip().startswith("#") and not line.startswith("#!"):
            if not run:
                start = i + 1
            run.append(line)
        elif run:
            blocks.append((start, run))
            run = []
    if run:
        blocks.append((start, run))
    return blocks


def scan(src: str) -> tuple[list[str], list[str]]:
    lines = src.splitlines()
    hard: list[str] = []
    soft: list[str] = []

    for start, block in comment_blocks(lines):
        body = prose("\n".join(block))
        words = len(body.split())

        if BANNER.match(block[0]):
            hard.append(f"L{start}: banner comment")
            continue
        if STEP.match(block[0]):
            hard.append(f"L{start}: step enumeration")
            continue

        if words > MAX_WORDS:
            hard.append(f"L{start}: {words}-word comment, ceiling is {MAX_WORDS}")
        elif sentences(body) > MAX_SENTENCES:
            hard.append(f"L{start}: {sentences(body)} sentences in one comment, "
                        f"ceiling is {MAX_SENTENCES}")
        elif len(block) > MAX_BLOCK_LINES:
            hard.append(f"L{start}: {len(block)}-line comment block, "
                        f"ceiling is {MAX_BLOCK_LINES}")

        if len(block) == 1:
            nxt = next((l for l in lines[start:start + 1] if l.strip()), "")
            ct, nt = tokens(body), tokens(nxt)
            if ct and nt and len(ct & nt) / len(ct) >= 0.6:
                hard.append(f"L{start}: comment restates the line below it")

    comment_lines = sum(len(b) for _, b in comment_blocks(lines))
    code_lines = sum(1 for l in lines if l.strip() and not l.strip().startswith("#"))

    if code_lines and len(lines) >= MIN_LINES:
        ratio = comment_lines / code_lines
        if ratio > DENSITY_HARD:
            hard.append(f"comment density {100 * ratio:.0f}% of code lines, "
                        f"well past the {100 * MAX_RATIO:.0f}% guideline")
        elif ratio > MAX_RATIO:
            soft.append(f"comment density {100 * ratio:.0f}%, guideline is "
                        f"{100 * MAX_RATIO:.0f}% (advisory, did not block)")

    try:
        tree = ast.parse(src)
    except SyntaxError:
        return hard, soft

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        doc = ast.get_docstring(node)
        if not doc:
            continue
        body = len(node.body) - 1
        if body < DOCSTRING_MIN:
            hard.append(f"L{node.lineno}: docstring on a {body}-statement "
                        f"function ({node.name})")
        elif len(doc.split()) > DOC_MAX_WORDS:
            hard.append(f"L{node.lineno}: {len(doc.split())}-word docstring "
                        f"({node.name}), ceiling is {DOC_MAX_WORDS}")

    return hard, soft


def in_roots(path: Path) -> bool:
    # -- an empty list checks every path
    roots = [Path(r).resolve() for r in profile.get("comment_check_roots")]
    return not roots or any(path.resolve().is_relative_to(r) for r in roots)


def block_count(path: str, sid: str) -> int:
    try:
        return json.loads((STATE_DIR / f"{sid}.json").read_text()).get(path, 0)
    except (OSError, ValueError):
        return 0


def bump(path: str, sid: str) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    f = STATE_DIR / f"{sid}.json"
    try:
        d = json.loads(f.read_text())
    except (OSError, ValueError):
        d = {}
    d[path] = d.get(path, 0) + 1
    f.write_text(json.dumps(d))


def main() -> None:
    payload = json.loads(sys.stdin.read() or "{}")

    fp = (payload.get("tool_input") or {}).get("file_path", "")
    path = Path(fp)
    if not fp.endswith(".py") or not path.exists() or not in_roots(path):
        return

    sid = payload.get("session_id", "none")
    if block_count(fp, sid) >= MAX_BLOCKS:
        return

    hard, soft = scan(path.read_text(errors="replace"))
    if not hard:
        return

    bump(fp, sid)
    shown = hard[:6]
    more = f" (+{len(hard) - len(shown)} more)" if len(hard) > len(shown) else ""
    lines = ["\n  ".join([f"{path.name} exceeds the comment budget:"] + shown) + more]
    if soft:
        lines.append("Also, not blocking:\n  " + "\n  ".join(soft))
    lines.append(
        "Shorten the flagged comments rather than deleting them. Cut the "
        "illustration, cut any clause that restates another, and lead with the "
        "label instead of the derivation. A comment that carries a real reason "
        "stays; it just gets shorter. Banners, step numbers, and restatements "
        f"go entirely. Worked example in {WORKED_EXAMPLE}."
    )
    print(json.dumps({"decision": "block", "reason": "\n\n".join(lines)}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
