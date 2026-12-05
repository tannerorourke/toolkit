#!/usr/bin/env python3
"""Check a diagram spec against the diagram-style contract, or emit Mermaid or draw.io XML from it.

Usage:
  python3 spec_tool.py check   spec.json
  python3 spec_tool.py mermaid spec.json  [> diagram.mmd]
  python3 spec_tool.py drawio  spec.json  [> diagram.drawio]

Exit codes: 0 clean (warnings allowed), 1 contract errors, 2 bad invocation.
The node count and node label length are warnings: a figure derived from source may exceed them.
Spec format: references/spec-format.md. Python 3.8+, standard library only.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET

MAX_NODES = 12
MAX_GROUPS = 4
MAX_ROLES = 4
MAX_NODE_WORDS = 4
MAX_GROUP_WORDS = 3
MAX_EDGE_WORDS = 2
TYPES = {"process", "model", "store", "data", "decision", "external", "actor"}
DIRECTIONS = {"LR", "TB"}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")

# Mermaid node brackets per type. Rounded rect for process and model.
MERMAID_SHAPE = {
    "process": ("(", ")"),
    "model": ("(", ")"),
    "store": ("[(", ")]"),
    "data": ("[/", "/]"),
    "decision": ("{", "}"),
    "external": ("[", "]"),
    "actor": ("((", "))"),
}
# draw.io default palette: colour name -> (fill, stroke).
PALETTE = {
    "blue": ("#dae8fc", "#6c8ebf"),
    "green": ("#d5e8d4", "#82b366"),
    "orange": ("#ffe6cc", "#d79b00"),
    "red": ("#f8cecc", "#b85450"),
    "purple": ("#e1d5e7", "#9673a6"),
    "yellow": ("#fff2cc", "#d6b656"),
    "grey": ("#f5f5f5", "#666666"),
}
# -- draw.io style and size per type; heights of 60 or 80 centre on an 80 px slot within the grid
DRAWIO_SHAPE = {
    "process": ("rounded=1;whiteSpace=wrap;html=1;", 120, 60),
    "model": ("rounded=1;whiteSpace=wrap;html=1;", 120, 60),
    "store": ("shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;", 120, 80),
    "data": ("shape=parallelogram;perimeter=parallelogramPerimeter;whiteSpace=wrap;html=1;fixedSize=1;", 120, 60),
    "decision": ("rhombus;whiteSpace=wrap;html=1;", 120, 80),
    "external": ("rounded=0;whiteSpace=wrap;html=1;dashed=1;", 120, 60),
    "actor": ("ellipse;whiteSpace=wrap;html=1;aspect=fixed;", 60, 60),
}
GROUP_STYLE = ("rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#666666;dashed=1;container=1;"
               "collapsible=0;verticalAlign=top;align=left;fontStyle=1;spacingLeft=8;spacingTop=2;")
EDGE_STYLE = ("edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;"
              "endArrow=block;endFill=1;strokeColor=#666666;")
# -- lane layout: a lane per group along the flow, nodes stacked across it in spec order;
#    every value a multiple of the 10 px grid, 50 px above the first node clears the label
PAD, TOP, SLOT_W, SLOT_H, LANE_GAP = 20, 50, 160, 120, 100


def words(s):
    return len([w for w in re.split(r"\s+", s.strip()) if w])


def check(spec):
    errors, warnings = [], []
    e, w = errors.append, warnings.append

    direction = spec.get("direction", "LR")
    if direction not in DIRECTIONS:
        e(f"direction must be LR or TB, got {direction!r}")
    title = spec.get("title", "")
    if title and words(title) > 6:
        w(f"title is {words(title)} words; keep it under 7")

    groups = spec.get("groups", [])
    group_ids = set()
    for g in groups:
        gid = g.get("id", "")
        if not ID_RE.match(gid):
            e(f"group id {gid!r} must be lowercase letters, digits, hyphens")
        if gid in group_ids:
            e(f"duplicate group id {gid!r}")
        group_ids.add(gid)
        if words(g.get("label", "")) > MAX_GROUP_WORDS:
            e(f"group {gid!r} label has {words(g['label'])} words; max {MAX_GROUP_WORDS}")
    if len(groups) > MAX_GROUPS:
        e(f"{len(groups)} groups; max {MAX_GROUPS}")

    roles = spec.get("roles", {})
    if len(roles) > MAX_ROLES:
        e(f"{len(roles)} colour roles; max {MAX_ROLES} (plus a legend)")
    for r, c in roles.items():
        if c not in PALETTE:
            e(f"role {r!r} uses colour {c!r}; use one of {sorted(PALETTE)}")

    nodes = spec.get("nodes", [])
    node_ids = set()
    if not nodes:
        e("spec has no nodes")
    if len(nodes) > MAX_NODES:
        w(f"{len(nodes)} nodes; target {MAX_NODES}. Split the diagram unless it is derived from source.")
    for n in nodes:
        nid = n.get("id", "")
        if not ID_RE.match(nid):
            e(f"node id {nid!r} must be lowercase letters, digits, hyphens")
        if nid in node_ids or nid in group_ids:
            e(f"duplicate id {nid!r}")
        node_ids.add(nid)
        label = n.get("label", "")
        if not label.strip():
            e(f"node {nid!r} has an empty label")
        elif words(label) > MAX_NODE_WORDS:
            w(f"node {nid!r} label {label!r} has {words(label)} words; target {MAX_NODE_WORDS}")
        if re.search(r"[.!?;:]$", label.strip()):
            e(f"node {nid!r} label ends in punctuation; labels are names, never sentences")
        if n.get("type", "process") not in TYPES:
            e(f"node {nid!r} type {n.get('type')!r} not in {sorted(TYPES)}")
        if "group" in n and n["group"] not in group_ids:
            e(f"node {nid!r} references unknown group {n['group']!r}")
        if "role" in n and n["role"] not in roles:
            e(f"node {nid!r} references unknown role {n['role']!r}")

    edges = spec.get("edges", [])
    seen, touched = set(), set()
    for ed in edges:
        a, b = ed.get("from"), ed.get("to")
        if a not in node_ids or b not in node_ids:
            e(f"edge {a!r} -> {b!r} references an unknown node")
            continue
        if a == b:
            e(f"edge {a!r} -> {b!r} is a self-loop")
        if (a, b) in seen:
            e(f"duplicate edge {a!r} -> {b!r}")
        seen.add((a, b))
        touched.update((a, b))
        if words(ed.get("label", "")) > MAX_EDGE_WORDS:
            e(f"edge {a!r} -> {b!r} label has {words(ed['label'])} words; max {MAX_EDGE_WORDS}")
    for nid in sorted(node_ids - touched):
        if len(nodes) > 1:
            w(f"node {nid!r} has no edges")
    if edges and all(ed.get("label") for ed in edges):
        w("every edge is labelled; most edges in a clean figure carry no label")
    return errors, warnings


def mermaid(spec):
    out = [f"flowchart {spec.get('direction', 'LR')}"]
    roles = spec.get("roles", {})
    by_group = {}
    for n in spec.get("nodes", []):
        by_group.setdefault(n.get("group"), []).append(n)

    def node_line(n, indent):
        l, r = MERMAID_SHAPE[n.get("type", "process")]
        label = n["label"].replace('"', "'")
        cls = f":::{n['role']}" if n.get("role") in roles else ""
        return f"{indent}{n['id']}{l}\"{label}\"{r}{cls}"

    for g in spec.get("groups", []):
        out.append(f"  subgraph {g['id']}[\"{g['label']}\"]")
        for n in by_group.get(g["id"], []):
            out.append(node_line(n, "    "))
        out.append("  end")
    for n in by_group.get(None, []):
        out.append(node_line(n, "  "))
    for ed in spec.get("edges", []):
        if ed.get("label"):
            out.append(f"  {ed['from']} -- \"{ed['label']}\" --> {ed['to']}")
        else:
            out.append(f"  {ed['from']} --> {ed['to']}")
    for role, colour in roles.items():
        fill, stroke = PALETTE[colour]
        out.append(f"  classDef {role} fill:{fill},stroke:{stroke};")
    return "\n".join(out) + "\n"


def drawio(spec):
    """Uncompressed draw.io XML on the 10 px grid: groups as lanes, a legend right of the last lane."""
    lr = spec.get("direction", "LR") == "LR"
    roles = spec.get("roles", {})
    nodes = spec.get("nodes", [])
    lanes = [(g, [n for n in nodes if n.get("group") == g["id"]]) for g in spec.get("groups", [])]
    loose = [n for n in nodes if "group" not in n]
    if loose:
        lanes.append((None, loose))
    depth = max(len(members) for _, members in lanes)
    group_of = {n["id"]: n.get("group") for n in nodes}
    edges = spec.get("edges", [])
    inner = sum(1 for ed in edges if group_of[ed["from"]] == group_of[ed["to"]] is not None)
    # -- members run along the flow when most edges stay inside a group (a chain), across it otherwise
    column = lr != (inner > len(edges) - inner)
    if column:
        lane_w, lane_h = SLOT_W, TOP + (depth - 1) * SLOT_H + 80 + PAD
    else:
        lane_w, lane_h = PAD + (depth - 1) * SLOT_W + 120 + PAD, TOP + 80 + PAD

    mxfile = ET.Element("mxfile", host="app.diagrams.net", type="device")
    diagram = ET.SubElement(mxfile, "diagram", id="diagram", name=spec.get("title", "Diagram"))
    model = ET.SubElement(diagram, "mxGraphModel", grid="1", gridSize="10", guides="1", tooltips="1",
                          connect="1", arrows="1", fold="1", page="1", pageScale="1", math="0", shadow="0")
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")

    def cell(geometry, **attrs):
        c = ET.SubElement(root, "mxCell", **attrs)
        ET.SubElement(c, "mxGeometry", {k: str(v) for k, v in geometry.items()}, **{"as": "geometry"})

    def fill(n):
        return "fillColor={};strokeColor={};".format(*PALETTE[roles[n["role"]]]) if n.get("role") in roles else ""

    parent_of, lane_of = {}, {}
    right = 0
    for k, (group, members) in enumerate(lanes):
        ox, oy = (40 + k * (lane_w + LANE_GAP), 40) if column else (40, 40 + k * (lane_h + LANE_GAP))
        right = max(right, ox + lane_w)
        parent = f"g-{group['id']}" if group else "1"
        if group:
            cell({"x": ox, "y": oy, "width": lane_w, "height": lane_h}, id=parent, value=group["label"],
                 style=GROUP_STYLE, vertex="1", parent="1")
        base_x, base_y = (PAD, TOP) if group else (ox + PAD, oy + TOP)
        for i, n in enumerate(members):
            style, w, h = DRAWIO_SHAPE[n.get("type", "process")]
            x = base_x + (0 if column else i * SLOT_W) + (120 - w) // 2
            y = base_y + (i * SLOT_H if column else 0) + (80 - h) // 2
            parent_of[n["id"]], lane_of[n["id"]] = parent, k
            cell({"x": x, "y": y, "width": w, "height": h}, id=n["id"], value=n["label"],
                 style=style + fill(n), vertex="1", parent=parent)
    for ed in edges:
        a, b = ed["from"], ed["to"]
        # -- an edge belongs to the innermost container holding both ends; layouts read it in that frame
        parent = parent_of[a] if parent_of[a] == parent_of[b] else "1"
        ports = ""
        if lane_of[a] != lane_of[b]:
            # -- a cross-lane edge leaves and enters on the facing sides, so it runs in the gap between lanes
            fwd = lane_of[b] > lane_of[a]
            near, far = ("1", "0") if fwd else ("0", "1")
            ports = (f"exitX={near};exitY=0.5;entryX={far};entryY=0.5;" if column
                     else f"exitX=0.5;exitY={near};entryX=0.5;entryY={far};")
        cell({"relative": "1"}, id=f"e-{a}-{b}", value=ed.get("label", ""), style=EDGE_STYLE + ports,
             edge="1", parent=parent, source=a, target=b)
    legend_x = (right + 40 + 9) // 10 * 10
    for i, (role, colour) in enumerate(roles.items()):
        cell({"x": legend_x, "y": 40 + i * 40, "width": 80, "height": 30}, id=f"legend-{role}",
             value=role.capitalize(), vertex="1", parent="1",
             style="text;html=1;align=center;verticalAlign=middle;fontSize=11;fillColor={};strokeColor={};".format(*PALETTE[colour]))
    return ET.tostring(mxfile, encoding="unicode") + "\n"


def main(argv):
    if len(argv) != 3 or argv[1] not in {"check", "mermaid", "drawio"}:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[2], encoding="utf-8") as f:
        spec = json.load(f)
    errors, warnings = check(spec)
    if argv[1] == "check":
        for m in errors:
            print(f"ERROR   {m}")
        for m in warnings:
            print(f"WARNING {m}")
        print(f"{len(errors)} errors, {len(warnings)} warnings")
        return 1 if errors else 0
    if errors:
        for m in errors:
            print(f"ERROR   {m}", file=sys.stderr)
        return 1
    sys.stdout.write(mermaid(spec) if argv[1] == "mermaid" else drawio(spec))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
