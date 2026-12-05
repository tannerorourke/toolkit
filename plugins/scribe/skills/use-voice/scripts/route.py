#!/usr/bin/env python3
"""Resolve and print the instruction stack for one piece of prose.

    route.py --path <file>                 voice and surface from the file, then the surface and anchor text
    route.py --pick <name> [--path <file>] a voice or surface named outright ($0), the rest resolved
    route.py --voice V --surface S         both named
    route.py --brief ...                   the two header lines only
    route.py --json ...                    the resolution as JSON
    route.py --table                       routing tables, as markdown, for routing.md
    route.py --test                        assert the examples in TEST resolve as named

The whole configuration is one JSON file with three keys: 'voices', 'surfaces'
and 'test'. It is <voice_pack>/routes.json when the profile key 'voice_pack'
names a folder holding one, and the shipped routes.example.json otherwise. A
voice is a reader cell, <floor>-<objective>; its anchor is voices/<voice>.md
when that file exists (else the cell is interpolated and 'nearest' names the
anchor to read). A surface is a document contract, surfaces/<surface>.md, with
the voice it defaults to. An anchor or a surface is read from the pack before
the plugin. Each file's "Routes here:" line is the description the tables show.

Voice precedence: --voice or --pick, the file's own 'voice:' key, the first
voice glob that matches, the surface's default. Surface precedence: --surface
or --pick, the first surface glob that matches. Globs match the end of the
path (as given and after symlinks): '*' never crosses a slash, '**/' is any
depth, so a location is written relative to the folder that anchors it.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts"))
import toolkit_profile  # noqa: E402

PACK = toolkit_profile.get("voice_pack")


def _find(rel):
    # -- the pack shadows the plugin, file by file
    for root in filter(None, (PACK, HERE)):
        if os.path.exists(os.path.join(root, rel)):
            return os.path.join(root, rel)
    return None


with open(_find("routes.json") or os.path.join(HERE, "routes.example.json"), encoding="utf-8") as _f:
    ROUTES = json.load(_f)
VOICES, SURFACES = ROUTES["voices"], ROUTES["surfaces"]
TEST = [(path, (voice, surface)) for path, voice, surface in ROUTES["test"]]


def _regex(pattern):
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?"); i += 3
        elif pattern[i] == "*":
            out.append("[^/]*"); i += 1
        elif pattern[i] == "[":
            j = pattern.index("]", i); out.append(pattern[i:j + 1]); i = j + 1
        else:
            out.append(re.escape(pattern[i])); i += 1
    return re.compile("(?:^|/)" + "".join(out) + "$")


def _match(table, path):
    cands = {path.replace("\\", "/"), os.path.realpath(path).replace("\\", "/")}
    for name, cfg in table.items():
        if any(_regex(g).search(c) for g in cfg["globs"] for c in cands):
            return name
    return None


def _frontmatter_voice(path):
    try:
        with open(path, encoding="utf-8") as f:
            head = f.read(4000)
    except OSError:
        return None
    if not head.startswith("---\n"):
        return None
    m = re.search(r"^voice:\s*(.+?)\s*$", head.split("\n---", 1)[0], re.M)
    if not m:
        return None
    key = re.sub(r"\s*/\s*", "-", m.group(1).strip()).replace(" ", "-").lower()
    return key if key in VOICES else m.group(1).strip()


def _routes_line(path, fallback):
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("Routes here:"):
                    return line[len("Routes here:"):].strip()
    except OSError:
        pass
    return fallback


def voice_file(voice):
    if _find(f"voices/{voice}.md"):
        return f"voices/{voice}.md", False
    near = VOICES.get(voice, {}).get("nearest")
    return (f"voices/{near}.md" if near else None), True


def resolve(path=None, voice=None, surface=None, pick=None):
    if pick:
        if pick in VOICES and not voice:
            voice = pick
        elif pick in SURFACES and not surface:
            surface = pick
        else:
            return {"error": f"'{pick}' is neither a voice nor a surface; voices: {', '.join(VOICES)}; surfaces: {', '.join(SURFACES)}"}
    r = {"voice": voice, "voice_source": "arg" if voice else None,
         "surface": surface, "surface_source": "arg" if surface else None}
    if path:
        if not r["surface"]:
            s = _match(SURFACES, path)
            if s:
                r.update(surface=s, surface_source="path")
        if not r["voice"]:
            key = _frontmatter_voice(path)
            if key:
                r.update(voice=key, voice_source="frontmatter")
            else:
                v = _match(VOICES, path)
                if v:
                    r.update(voice=v, voice_source="path")
    if not r["voice"] and r["surface"]:
        d = SURFACES[r["surface"]].get("voice")
        if d:
            r.update(voice=d, voice_source="surface-default")
    if r["voice"]:
        f, interp = voice_file(r["voice"])
        r["voice_file"] = f
        r["interpolated"] = interp
    if r["surface"]:
        cfg = SURFACES[r["surface"]]
        r["surface_file"] = None if cfg.get("skill") else f"surfaces/{r['surface']}.md"
        if cfg.get("skill"):
            r["skill"] = cfg["skill"]
    return r


def render(r, brief=False):
    if "error" in r:
        return r["error"]
    lines = []
    if r["voice"]:
        note = f" (interpolated cell, nearest anchor)" if r.get("interpolated") else ""
        lines.append(f"voice={r['voice']} source={r['voice_source']} anchor={r.get('voice_file') or 'none'}{note}")
    else:
        lines.append("voice=unrouted: answer the two questions in SKILL.md and declare the cell")
    if r["surface"]:
        tail = f"skill={r['skill']}" if r.get("skill") else f"file={r['surface_file']}"
        lines.append(f"surface={r['surface']} source={r['surface_source']} {tail}")
    else:
        lines.append("surface=none: infer one from the request or content, or draft on the voice alone")
    if brief:
        return "\n".join(lines)
    for label in ("surface_file", "voice_file"):  # anchor last, read right before drafting
        f = r.get(label)
        if f:
            note = " (match its register and rhythm; take no content from it)" if label == "voice_file" else ""
            if not _find(f):
                lines.append(f"\n--- {f}: no such file in the pack or the plugin; draft on the rows in SKILL.md")
                continue
            with open(_find(f), encoding="utf-8") as fh:
                lines.append(f"\n--- {_find(f)}{note}\n{fh.read().rstrip()}")
    lines.append("\n--- tweaks\nWhat the user asks for on this piece stacks last and supersedes all of the above, for this piece only.")
    return "\n".join(lines)


def table():
    out = ["| Surface | Globs | Routes here | Default voice |", "| --- | --- | --- | --- |"]
    for name, cfg in SURFACES.items():
        globs = ", ".join(f"`{g}`" for g in cfg["globs"]) or "no file; the request names it"
        desc = cfg.get("routes") or _routes_line(_find(f"surfaces/{name}.md") or "", "")
        out.append(f"| `{name}` | {globs} | {desc} | {cfg['voice'] or cfg.get('skill')} |")
    out += ["", "| Voice | Globs | Routes here | Anchor |", "| --- | --- | --- | --- |"]
    for name, cfg in VOICES.items():
        globs = ", ".join(f"`{g}`" for g in cfg["globs"]) or "reached through a surface or the request"
        desc = cfg.get("routes") or _routes_line(_find(f"voices/{name}.md") or "", "")
        f, interp = voice_file(name)
        anchor = f"interpolated, reads `{f}`" if interp else f"`{f}`"
        out.append(f"| `{name}` | {globs} | {desc} | {anchor} |")
    return "\n".join(out)


def main(argv):
    if "--table" in argv:
        print(table()); return 0
    if "--test" in argv:
        bad = 0
        for path, want in TEST:
            r = resolve(path=path)
            got = (r["voice"], r["surface"])
            ok = got == want
            bad += not ok
            print(("OK  " if ok else "FAIL") + f" {path} -> {got}")
        return 1 if bad else 0
    opts, i, path = {}, 0, None
    while i < len(argv):
        a = argv[i]
        if a in ("--path", "--pick", "--voice", "--surface"):
            opts[a[2:]] = argv[i + 1]; i += 2
        elif a.startswith("--"):
            i += 1
        else:
            path = a; i += 1
    path = opts.pop("path", path)
    if not path and not opts:
        print(__doc__); return 2
    r = resolve(path=path, **opts)
    if "--json" in argv:
        print(json.dumps(r))
    else:
        print(render(r, brief="--brief" in argv))
    return 0 if "error" not in r else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
