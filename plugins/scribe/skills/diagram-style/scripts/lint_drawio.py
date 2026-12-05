#!/usr/bin/env python3
"""Lint a .drawio file against the diagram-style contract; optionally snap geometry to the grid.

Usage:
  python3 lint_drawio.py diagram.drawio
  python3 lint_drawio.py diagram.drawio --snap            # rewrites the file with snapped geometry
  python3 lint_drawio.py diagram.drawio --snap -o out.drawio
  python3 lint_drawio.py diagram.drawio --grid 20 --max-nodes 16

Checks (ERROR unless noted): node count (WARNING), node label words (WARNING),
edge label words, off-grid geometry, overlapping sibling nodes, edges against the
dominant flow direction (WARNING), non-uniform sizes within one shape (WARNING),
more than four fill colours (WARNING), non-orthogonal edges (WARNING).

Exit codes: 0 clean (warnings allowed), 1 errors, 2 bad invocation or unreadable file.
Reads compressed and uncompressed diagrams. Writes uncompressed. Standard library only.
"""
import argparse
import base64
import html
import re
import sys
import urllib.parse
import zlib
import xml.etree.ElementTree as ET

MAX_NODE_WORDS = 4
MAX_EDGE_WORDS = 2
MAX_FILLS = 4
NON_NODE_STYLE = ("edgeLabel", "text;", "shape=image", "image;")
CONTAINER_STYLE = ("container=1", "swimlane", "group")


def words(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return len([w for w in re.split(r"\s+", s.strip()) if w])


def style_has(style, *keys):
    return any(k in (style or "") for k in keys)


def shape_key(style):
    first = (style or "").split(";")[0]
    if first.startswith("shape="):
        return first
    if first in ("rhombus", "ellipse", "triangle", "hexagon"):
        return first
    return "rounded=1" if "rounded=1" in (style or "") else "rect"


def fill_of(style):
    m = re.search(r"fillColor=([^;]+)", style or "")
    return m.group(1).lower() if m and m.group(1).lower() not in ("none", "default") else None


def load_model(diagram):
    """Return the mxGraphModel element of a diagram, inflating if it is compressed."""
    model = diagram.find("mxGraphModel")
    if model is not None:
        return model, False
    text = (diagram.text or "").strip()
    if not text:
        raise ValueError("diagram element is empty")
    raw = zlib.decompress(base64.b64decode(text), -15).decode("utf-8")
    return ET.fromstring(urllib.parse.unquote(raw)), True


def lint(model, grid, max_nodes):
    errors, warnings = [], []
    e, w = errors.append, warnings.append
    root = model.find("root")
    cells = list(root.findall("mxCell"))
    by_id = {c.get("id"): c for c in cells}

    def geom(c):
        g = c.find("mxGeometry")
        if g is None or g.get("relative") == "1":
            return None
        try:
            return [float(g.get(k, 0)) for k in ("x", "y", "width", "height")]
        except ValueError:
            return None

    nodes, containers, edges = [], [], []
    for c in cells:
        style = c.get("style") or ""
        if c.get("edge") == "1":
            edges.append(c)
        elif c.get("vertex") == "1":
            if style_has(style, *NON_NODE_STYLE):
                continue
            if style_has(style, *CONTAINER_STYLE):
                containers.append(c)
            else:
                nodes.append(c)

    if len(nodes) > max_nodes:
        w(f"{len(nodes)} nodes; target {max_nodes}. Split the diagram unless it is derived from source.")

    for n in nodes:
        label = n.get("value", "")
        if words(label) > MAX_NODE_WORDS:
            w(f"node {n.get('id')} label has {words(label)} words (target {MAX_NODE_WORDS}): {html.unescape(label)[:60]!r}")
    for c in containers:
        if words(c.get("value", "")) > 3:
            e(f"container {c.get('id')} label has {words(c.get('value'))} words (max 3)")
    for ed in edges:
        label = ed.get("value", "")
        if words(label) > MAX_EDGE_WORDS:
            e(f"edge {ed.get('id')} label has {words(label)} words (max {MAX_EDGE_WORDS}): {html.unescape(label)[:60]!r}")
        if "orthogonalEdgeStyle" not in (ed.get("style") or ""):
            w(f"edge {ed.get('id')} is not orthogonal (add edgeStyle=orthogonalEdgeStyle)")
        for end in ("source", "target"):
            if ed.get(end) not in by_id:
                e(f"edge {ed.get('id')} has no {end} cell; dangling connectors drift when moved")

    # Grid
    off = []
    for c in nodes + containers:
        g = geom(c)
        if g and any(abs(v / grid - round(v / grid)) > 1e-6 for v in g):
            off.append(f"{c.get('id')} ({g[0]:g},{g[1]:g} {g[2]:g}x{g[3]:g})")
    if off:
        e(f"{len(off)} cells off the {grid}px grid: " + ", ".join(off[:8]) + (" ..." if len(off) > 8 else "") + "  (run with --snap)")

    # Overlap among siblings (same parent); containers compared with sibling containers only
    def boxes(items):
        out = []
        for c in items:
            g = geom(c)
            if g:
                out.append((c.get("id"), c.get("parent"), g))
        return out

    for group in (boxes(nodes), boxes(containers)):
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                if a[1] != b[1]:
                    continue
                ax, ay, aw, ah = a[2]
                bx, by, bw, bh = b[2]
                if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
                    e(f"cells {a[0]} and {b[0]} overlap")

    # Uniform sizes per shape
    sizes = {}
    for n in nodes:
        g = geom(n)
        if g:
            sizes.setdefault(shape_key(n.get("style")), set()).add((g[2], g[3]))
    for k, s in sizes.items():
        if len(s) > 1:
            w(f"shape {k} has {len(s)} different sizes: {sorted(s)}; one size per shape")

    # Fill colours
    fills = {fill_of(n.get("style")) for n in nodes} - {None}
    if len(fills) > MAX_FILLS:
        w(f"{len(fills)} fill colours; max {MAX_FILLS} plus a legend")

    # Flow direction: absolute centres (walk parents), then dominant axis
    def centre(c):
        x = y = 0.0
        cur = c
        while cur is not None:
            g = geom(cur)
            if g is None:
                break
            if cur is c:
                x, y = g[0] + g[2] / 2, g[1] + g[3] / 2
            else:
                x, y = x + g[0], y + g[1]
            cur = by_id.get(cur.get("parent"))
        return x, y

    vec = []
    for ed in edges:
        s, t = by_id.get(ed.get("source")), by_id.get(ed.get("target"))
        if s is None or t is None:
            continue
        sx, sy = centre(s)
        tx, ty = centre(t)
        vec.append((ed.get("id"), tx - sx, ty - sy))
    if vec:
        horiz = sum(abs(dx) for _, dx, _ in vec) >= sum(abs(dy) for _, _, dy in vec)
        against = [i for i, dx, dy in vec if (dx < -1e-6 if horiz else dy < -1e-6)]
        if against:
            w(f"{len(against)} edges run against the dominant {'left-to-right' if horiz else 'top-to-bottom'} flow: {', '.join(against[:6])}")
    return errors, warnings


def snap(model, grid):
    changed = 0
    for g in model.iter("mxGeometry"):
        if g.get("relative") == "1":
            continue
        for k in ("x", "y", "width", "height"):
            v = g.get(k)
            if v is None:
                continue
            try:
                f = float(v)
            except ValueError:
                continue
            s = round(f / grid) * grid
            if abs(s - f) > 1e-6:
                g.set(k, f"{s:g}")
                changed += 1
    return changed


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--grid", type=int, default=10)
    p.add_argument("--max-nodes", type=int, default=12)
    p.add_argument("--snap", action="store_true", help="snap geometry to the grid and write the file")
    p.add_argument("-o", "--output", help="output path for --snap (default: in place)")
    a = p.parse_args(argv[1:])

    try:
        tree = ET.parse(a.file)
    except (ET.ParseError, OSError) as ex:
        print(f"error: cannot read {a.file}: {ex}", file=sys.stderr)
        return 2
    mxfile = tree.getroot()
    diagrams = mxfile.findall("diagram") if mxfile.tag == "mxfile" else [mxfile]
    if not diagrams:
        print("error: no diagram element found", file=sys.stderr)
        return 2

    rc = 0
    for i, d in enumerate(diagrams):
        try:
            model, compressed = load_model(d)
        except Exception as ex:
            print(f"error: cannot decode diagram {i}: {ex}", file=sys.stderr)
            return 2
        if a.snap:
            n = snap(model, a.grid)
            if compressed:
                d.text = None
                d.append(model)
            print(f"diagram {i}: snapped {n} coordinates to {a.grid}px")
        errors, warnings = lint(model, a.grid, a.max_nodes)
        name = d.get("name", f"diagram {i}")
        for m in errors:
            print(f"ERROR   [{name}] {m}")
        for m in warnings:
            print(f"WARNING [{name}] {m}")
        print(f"[{name}] {len(errors)} errors, {len(warnings)} warnings")
        rc = rc or (1 if errors else 0)

    if a.snap:
        out = a.output or a.file
        tree.write(out, encoding="utf-8", xml_declaration=False)
        print(f"wrote {out}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
