"""Guard a docs refresh: snapshot a plugin's skills before edits, then prove the edits kept every
skill's shape, stayed inside the plugin's skills folder and the source manifest, and left git's HEAD and index untouched.

    python3 shape.py snapshot REPO_ROOT PLUGIN_DIR > before.json
    python3 shape.py check REPO_ROOT PLUGIN_DIR before.json
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.M)
FENCE = re.compile(r"^```.*?^```", re.M | re.S)
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
FROZEN_DIRS = ("scripts", "assets")
GROWTH_CAP = 1.10
MANIFEST = Path(__file__).resolve().parents[1] / "sources.json"


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True).stdout


def dirty_paths(root: Path) -> set[str]:
    return {line[3:].split(" -> ")[-1] for line in git(root, "status", "--porcelain", "-uall").splitlines()}


def frontmatter_field(text: str, key: str) -> str | None:
    m = FRONTMATTER.match(text)
    hit = m and re.search(rf"^{key}:\s*(.*)$", m.group(1), re.M)
    return hit.group(1).strip() if hit else None


def headings(text: str) -> list[str]:
    # -- '#' lines inside code fences are shell comments, not headings
    return [f"{len(h)} {t}" for h, t in HEADING.findall(FENCE.sub("", FRONTMATTER.sub("", text)))]


def snapshot(root: Path, plugin: Path) -> dict:
    files = {}
    for f in sorted((plugin / "skills").rglob("*")):
        if not f.is_file() or "__pycache__" in f.parts:
            continue
        data = f.read_bytes()
        entry = {"sha": hashlib.sha256(data).hexdigest()}
        if f.suffix == ".md":
            text = data.decode()
            entry["headings"] = headings(text)
            if f.name == "SKILL.md":
                entry["name"] = frontmatter_field(text, "name")
                entry["description"] = frontmatter_field(text, "description")
                entry["words"] = len(FRONTMATTER.sub("", text).split())
        files[str(f.relative_to(root))] = entry
    return {
        "head": git(root, "rev-parse", "HEAD").strip(),
        "index": hashlib.sha256(git(root, "diff", "--cached", "--binary").encode()).hexdigest(),
        "dirty": sorted(dirty_paths(root)),
        "files": files,
    }


def is_subsequence(short: list[str], long: list[str]) -> bool:
    it = iter(long)
    return all(any(x == y for y in it) for x in short)


def check(before: dict, after: dict, root: Path, plugin: Path) -> tuple[list[str], list[str], list[str]]:
    errors, warnings = [], []
    if after["head"] != before["head"]:
        errors.append(f"HEAD moved from {before['head'][:9]} to {after['head'][:9]}: a commit was made")
    if after["index"] != before["index"]:
        errors.append("the git index changed: something was staged or unstaged")

    allowed = [str((plugin / "skills").relative_to(root)) + "/"]
    if MANIFEST.is_relative_to(root):
        allowed.append(str(MANIFEST.relative_to(root)))
    for p in sorted(set(after["dirty"]) - set(before["dirty"])):
        if not p.startswith(tuple(allowed)):
            errors.append(f"{p}: changed outside {allowed[0]} and the source manifest")

    b, a = before["files"], after["files"]
    for p in sorted(b.keys() - a.keys()):
        errors.append(f"{p}: deleted")
    for p in sorted(a.keys() - b.keys()):
        errors.append(f"{p}: new file; propose it in the report instead")

    changed = sorted(p for p in b.keys() & a.keys() if a[p]["sha"] != b[p]["sha"])
    for p in changed:
        old, new = b[p], a[p]
        if any(part in FROZEN_DIRS for part in Path(p).parts):
            errors.append(f"{p}: scripts and assets are never edited by a refresh")
        if "headings" not in old:
            continue
        if Path(p).name == "SKILL.md":
            if new["headings"] != old["headings"]:
                errors.append(f"{p}: headings added, removed, renamed, or reordered")
            if new["name"] != old["name"]:
                errors.append(f"{p}: frontmatter name changed")
            if new["description"] != old["description"]:
                warnings.append(f"{p}: description changed; name the stale fact it corrected in the report")
            if new["words"] > old["words"] * GROWTH_CAP:
                errors.append(f"{p}: body grew {old['words']} to {new['words']} words; move detail to references/")
        elif not is_subsequence(old["headings"], new["headings"]):
            errors.append(f"{p}: an existing heading was removed, renamed, or reordered")
    return errors, warnings, changed


def main() -> int:
    mode, root, plugin = sys.argv[1], Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()
    if mode == "snapshot":
        json.dump(snapshot(root, plugin), sys.stdout, indent=1)
        return 0
    before = json.loads(Path(sys.argv[4]).read_text())
    errors, warnings, changed = check(before, snapshot(root, plugin), root, plugin)
    for p in changed:
        print(f"changed  {p}")
    for w in warnings:
        print(f"WARNING  {w}")
    for e in errors:
        print(f"ERROR    {e}")
    print(f"{len(changed)} changed, {len(warnings)} warning(s), {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
