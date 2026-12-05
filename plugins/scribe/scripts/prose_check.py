#!/usr/bin/env python3
"""
prose_check.py -- PostToolUse hook blocking mechanical prose faults in markdown.

Registered by this plugin's hooks.json on Edit|Write|NotebookEdit. Fires on
every .md path. Scans the tool input (Write content or Edit new_string), never
the file, so prose already in a note never trips it.

    echo '{"session_id": "s", "tool_input": {"file_path": "a.md", "content": "..."}}' | python3 prose_check.py

  hard  blocks. An em dash. Underscore italics outside a code span. A
        "not X, but Y" contrast.
  soft  reported alongside a hard finding, never blocks alone. A sentence
        opening on "So". "which means" or "this means". A heading restated
        by its first sentence (token overlap). A closing-summary opener. A
        reference to a prior state: "renamed from", "previously", "formerly".

Code fences, code spans, math, URLs, and link targets are stripped before any
check runs, so a rule file can name a pattern in backticks without tripping.

Silent on pass. Capped at MAX_BLOCKS per file per session, counted in
STATE_DIR/<session_id>.json. Every path exits 0.

The instruction twin is invariant 5 (Mechanics) in skills/use-voice/SKILL.md,
which states each check here as a rule, clause for clause.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MAX_BLOCKS = 2         # -- per file, per session
RESTATE = 0.6          # -- heading tokens found in its first sentence

STATE_DIR = Path("/tmp/claude-prose-check")

STRIP = (
    re.compile(r"```.*?```", re.S),          # -- fenced code
    re.compile(r"`[^`\n]*`"),                # -- code span
    re.compile(r"\$\$.*?\$\$", re.S),        # -- display math
    re.compile(r"\$[^$\n]*\$"),              # -- inline math
    re.compile(r"https?://\S+"),             # -- bare url
    re.compile(r"\]\([^)\n]*\)"),            # -- markdown link target
    re.compile(r"\[\[[^\]\n]*\]\]"),         # -- wikilink
)

EM_DASH = re.compile("—")
UNDERSCORE_ITALIC = re.compile(r"(?<![\w\\/])_(?=[^_\s])[^_\n]*?[^_\s]_(?![\w/])|(?<![\w\\/])_[^_\s]_(?![\w/])")
NOT_BUT = re.compile(r"(?:\bnot\b|n't\b)[^.;:!?\n]{0,80}?,\s+but\b", re.I)

SO_OPEN = re.compile(r"(?:^|[.!?]\s+)So\b[\s,]", re.M)
MEANS = re.compile(r"\b(?:which|this) means\b", re.I)
SUMMARY_OPEN = re.compile(r"^(?:In summary|In short|To summarize|To sum up|In conclusion|Overall|All in all|Taken together|The key takeaway)\b", re.M | re.I)
PRIOR_STATE = re.compile(r"\b(?:renamed from|previously|formerly)\b", re.I)

HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*$")
WORD = re.compile(r"[a-z][a-z0-9]*")
STOPWORDS = {"the", "a", "an", "to", "of", "for", "and", "then", "this", "that",
             "we", "it", "is", "in", "on", "with", "from", "now", "here", "how",
             "what", "when", "why", "or", "at", "as", "by"}


def tokens(text: str) -> set[str]:
    return {w for w in WORD.findall(text.lower()) if w not in STOPWORDS and len(w) > 2}


def stripped(src: str) -> str:
    # -- replace with spaces, not deletion, so line numbers survive
    for pat in STRIP:
        src = pat.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), src)
    return src


def line_of(src: str, pos: int) -> int:
    return src.count("\n", 0, pos) + 1


def first_sentence_after(lines: list[str], i: int) -> str:
    for line in lines[i + 1:]:
        s = line.strip()
        if not s or s.startswith("#"):
            if s.startswith("#"):
                return ""
            continue
        if s.startswith(("|", "```", "---", "<")):
            return ""
        s = re.sub(r"^[-*>\d.)\s]+", "", s)
        return re.split(r"(?<=[.!?])\s", s, maxsplit=1)[0]
    return ""


def scan(src: str) -> tuple[list[str], list[str]]:
    text = stripped(src)
    hard: list[str] = []
    soft: list[str] = []

    for m in EM_DASH.finditer(text):
        hard.append(f"L{line_of(text, m.start())}: em dash")
    for m in UNDERSCORE_ITALIC.finditer(text):
        hard.append(f"L{line_of(text, m.start())}: underscore italics ({m.group(0)[:30]})")
    for m in NOT_BUT.finditer(text):
        hard.append(f"L{line_of(text, m.start())}: not X, but Y ({m.group(0)[:40]})")

    for m in SO_OPEN.finditer(text):
        soft.append(f"L{line_of(text, m.end())}: sentence opens on 'So'")
    for m in MEANS.finditer(text):
        soft.append(f"L{line_of(text, m.start())}: '{m.group(0)}' bridges to an entailment")
    for m in SUMMARY_OPEN.finditer(text):
        soft.append(f"L{line_of(text, m.start())}: closing-summary opener '{m.group(0)}'")
    for m in PRIOR_STATE.finditer(text):
        soft.append(f"L{line_of(text, m.start())}: prior-state reference '{m.group(0)}'")

    lines = text.splitlines()
    for i, line in enumerate(lines):
        h = HEADING.match(line)
        if not h:
            continue
        ht = tokens(h.group(1))
        if len(ht) < 2:
            continue
        st = tokens(first_sentence_after(lines, i))
        if st and len(ht & st) / len(ht) >= RESTATE:
            soft.append(f"L{i + 1}: heading restated in its first sentence")

    return hard, soft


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
    ti = payload.get("tool_input") or {}
    fp = ti.get("file_path", "")
    if not fp.endswith(".md"):
        return

    src = ti.get("content")
    where = ""
    if src is None:
        src = ti.get("new_string")
        where = "edit "
    if not src:
        return

    sid = payload.get("session_id", "none")
    if block_count(fp, sid) >= MAX_BLOCKS:
        return

    hard, soft = scan(src)
    if not hard:
        return

    bump(fp, sid)
    shown = hard[:6]
    more = f" (+{len(hard) - len(shown)} more)" if len(hard) > len(shown) else ""
    name = Path(fp).name
    lines = ["\n  ".join([f"{name} breaks the prose mechanics ({where}line numbers):"] + shown) + more]
    if soft:
        lines.append("Also, not blocking:\n  " + "\n  ".join(soft))
    lines.append(
        "Rewrite the flagged spans in place. An em dash becomes a comma, a colon, "
        "or a new sentence. Underscore italics become single asterisks. A 'not X, "
        "but Y' keeps Y and drops the contrast. The rules are the Mechanics list in the "
        "scribe:use-voice skill's SKILL.md, invariant 5; the voice is in the skill."
    )
    print(json.dumps({"decision": "block", "reason": "\n\n".join(lines)}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
