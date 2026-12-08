#!/usr/bin/env python3
"""Validate a skill folder against the Agent Skills contract.

Usage:
    python3 validate_skill.py path/to/skill-folder

Exit codes: 0 = clean or warnings only, 1 = errors found, 2 = bad invocation.

Checks the mechanical rules that language instructions get wrong: folder
naming, exact SKILL.md spelling, frontmatter delimiters, name/description
constraints, forbidden angle brackets, and dead links to bundled files.
"""

import os
import re
import sys

KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
RESERVED = ("claude", "anthropic")
BUNDLED_DIRS = ("scripts", "references", "assets")
# backtick-quoted or markdown-linked paths pointing into a bundled dir
LINK_PATTERNS = (
    re.compile(r"`((?:scripts|references|assets)/[^`\s]+)`"),
    re.compile(r"\]\(((?:\./)?(?:scripts|references|assets)/[^)\s]+)\)"),
)

errors: list[str] = []
warnings: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def parse_frontmatter(text: str):
    """Return (frontmatter_dict, raw_frontmatter, body) or (None, None, text)."""
    if not text.startswith("---"):
        return None, None, text
    lines = text.split("\n")
    if lines[0].strip() != "---":
        return None, None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            raw = "\n".join(lines[1:i])
            body = "\n".join(lines[i + 1:])
            break
    else:
        return None, None, text
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(raw)
        if not isinstance(data, dict):
            data = None
    except Exception as e:
        # -- a lenient host loads invalid YAML and a strict one (claude.ai upload)
        #    rewrites or rejects it, so the two copies silently diverge
        if type(e).__module__.startswith("yaml"):
            err(f"frontmatter is not valid YAML ({str(e).splitlines()[0]}); quote values containing ': '")
        # Fallback: top-level `key: value` scalars only. Enough for name and
        # description, which are the two fields every check below needs.
        data = {}
        for line in raw.split("\n"):
            m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
            if m:
                data[m.group(1)] = m.group(2).strip().strip("\"'")
    return data, raw, body


def check(path: str) -> None:
    path = os.path.abspath(path.rstrip("/"))
    folder = os.path.basename(path)

    if not os.path.isdir(path):
        print(f"error: not a directory: {path}", file=sys.stderr)
        sys.exit(2)

    # Folder naming
    if not KEBAB.match(folder):
        err(f"folder name '{folder}' is not kebab-case (lowercase, digits, single hyphens)")
    if any(r in folder.lower() for r in RESERVED):
        err(f"folder name '{folder}' uses a reserved word ({' or '.join(RESERVED)})")

    entries = os.listdir(path)

    if "README.md" in entries:
        err("README.md must not live inside a skill folder; put prose in SKILL.md or references/")

    stray = [
        e
        for e in entries
        if os.path.isdir(os.path.join(path, e)) and e not in BUNDLED_DIRS and not e.startswith(".")
    ]
    for s in stray:
        warn(f"non-standard subdirectory '{s}/' (expected scripts/, references/, or assets/)")

    # SKILL.md, exact spelling
    if "SKILL.md" not in entries:
        variants = [e for e in entries if e.lower() == "skill.md"]
        if variants:
            err(f"found '{variants[0]}' but the file must be named exactly SKILL.md (case-sensitive)")
        else:
            err("no SKILL.md in the skill folder")
        report()
        return

    skill_path = os.path.join(path, "SKILL.md")
    with open(skill_path, encoding="utf-8") as f:
        text = f.read()

    fm, raw, body = parse_frontmatter(text)
    if fm is None:
        err("SKILL.md has no YAML frontmatter delimited by --- on the first line and a closing ---")
        report()
        return

    if "<" in raw or ">" in raw:
        err("frontmatter contains angle brackets (< or >), which are forbidden for security reasons")

    # name
    name = fm.get("name")
    if not name:
        err("frontmatter is missing the required 'name' field")
    else:
        name = str(name)
        if not KEBAB.match(name):
            err(f"name '{name}' is not kebab-case (no spaces, capitals, or underscores)")
        if any(r in name.lower() for r in RESERVED):
            err(f"name '{name}' uses a reserved word ({' or '.join(RESERVED)})")
        if name != folder:
            err(f"name '{name}' does not match folder name '{folder}'")

    # description
    desc = fm.get("description")
    if not desc:
        err("frontmatter is missing the required 'description' field")
    else:
        desc = str(desc)
        if len(desc) > 1024:
            err(f"description is {len(desc)} characters; the limit is 1024")
        if "<" in desc or ">" in desc:
            err("description contains angle brackets (< or >)")
        if len(desc) < 40:
            warn(f"description is only {len(desc)} characters; it probably does not state both what and when")
        low = desc.lower()
        if not any(k in low for k in ("use when", "when the", "when a", "trigger", "invoke when", "use for")):
            warn("description states no trigger condition (no 'use when' / 'trigger' phrasing); it will undertrigger")

    unknown = set(fm) - {
        "name",
        "description",
        "license",
        "compatibility",
        "allowed-tools",
        "metadata",
        "model",
        "disable-model-invocation",
        "argument-hint",
    }
    for u in sorted(unknown):
        warn(f"unrecognized frontmatter field '{u}' (put custom fields under metadata:)")

    # Body size
    words = len(body.split())
    if words > 5000:
        err(f"SKILL.md body is {words} words; keep it under 5000 and move detail to references/")
    elif words > 3500:
        warn(f"SKILL.md body is {words} words; consider moving detail to references/")
    if words < 30:
        warn("SKILL.md body is nearly empty")

    # Dead links to bundled files
    seen = set()
    for pattern in LINK_PATTERNS:
        for m in pattern.finditer(body):
            rel = m.group(1).lstrip("./")
            if rel in seen:
                continue
            seen.add(rel)
            target = os.path.join(path, rel)
            if not os.path.exists(target) and not os.path.exists(target.rstrip("/")):
                err(f"SKILL.md references '{rel}' but that file does not exist in the skill folder")

    # Orphaned bundled files
    for d in BUNDLED_DIRS:
        dpath = os.path.join(path, d)
        if not os.path.isdir(dpath):
            continue
        for root, dirs, files in os.walk(dpath):
            dirs[:] = [x for x in dirs if x != "__pycache__" and not x.startswith(".")]
            for fn in files:
                if fn.startswith(".") or fn.endswith(".pyc"):
                    continue
                rel = os.path.relpath(os.path.join(root, fn), path).replace(os.sep, "/")
                if rel not in seen and rel not in body:
                    warn(f"'{rel}' is bundled but never referenced from SKILL.md")

    report()


def report() -> None:
    for w in warnings:
        print(f"warn:  {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
        sys.exit(1)
    print(f"\nclean: 0 errors, {len(warnings)} warning(s)")
    sys.exit(0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    check(sys.argv[1])
