---
name: diagram-style
description: Content and layout contract for project diagrams (architecture, pipeline, data-flow, system and ML-model figures for READMEs, papers and plans) that keeps them terse, visual, aligned and editable in a GUI. Use when the user asks to diagram, draw, sketch, visualize, map or chart a system, pipeline, architecture, flow or model, asks for a figure, schematic or .drawio file, asks to diagram code, Terraform, compose, SQL or an API schema, or asks to fix a wordy, cluttered or misaligned diagram. Writes a spec first, then an editable draw.io diagram by whichever route the surface offers (the draw.io connector, the drawio plugin plus draw.io CLI in Claude Code, the drawio-skill importers for source-derived diagrams, or Mermaid to paste into draw.io). Never delivers raw SVG as the only output. Do NOT use for charts of data series, slide decks or UI mockups; draw.io XML mechanics stay with the drawio plugin.
license: MIT
compatibility: Scripts need Python 3.8 or later, standard library only. PNG review and export need the draw.io Desktop CLI, called through scripts/drawio. Route D needs the vendored drawio-skill at ~/.claude/skills/drawio-skill. Auto-layout needs the draw.io connector (ELK), draw.io itself, or Graphviz on route D. With none of these, the deliverable is Mermaid for pasting into draw.io.
metadata:
  author: Tanner O'Rourke
  version: '1.2.0'
---

# Diagram style

This skill decides what a diagram shows and which route produces it. The drawio plugin and the draw.io connector own the XML mechanics; the vendored drawio-skill owns importers from source and layout-preserving sync; this skill owns the content contract, the route choice and the review loop around all three.

Commands name this skill's files relative to its directory, `${CLAUDE_SKILL_DIR}`. When the working directory is elsewhere, prefix them with that path.

## Critical

1. **Spec before pixels.** Write the spec (`references/spec-format.md`), run `python3 scripts/spec_tool.py check spec.json`, and show the user the node and edge table before anything is drawn. The user corrects the table, never the picture. Draw only when the check reports 0 errors. Route D skips the spec: the source is the spec.
2. **A generator places nodes; the model tunes them.** Start from `spec_tool.py drawio`, ELK (connector, CLI `--layout`, or Arrange > Layout), Graphviz on route D, or Mermaid. Hand-tuned coordinates, ports and waypoints are allowed only on the 10 px grid and only after `python3 scripts/lint_drawio.py file.drawio` reports 0 errors.
3. **The deliverable is editable.** A `.drawio` file, a diagram rendered by the draw.io connector, or Mermaid for draw.io's Mermaid import. A PNG or SVG is an export beside the editable source, never the only output.

## Contract

- Node labels: target at most 4 words, a name, never a sentence. Edge labels: at most 2 words, and most edges carry none. Explanation goes in the caption or the surrounding prose.
- Target at most 12 nodes and at most 4 groups per figure. A bigger hand-written system is two figures; a figure derived from source may run larger.
- The node-count and node-label targets are warnings in both scripts. Every other limit is an error. Resolve each warning or name it to the user in one line.
- Shape encodes type (`references/shapes.md`): rounded rectangle for a process or model, cylinder for a store, parallelogram for data, rhombus for a decision, dashed rectangle for an external system.
- Colour encodes role: at most 4 fills from the draw.io default palette, with a legend. Groups are dashed containers with a 1 to 3 word label.
- Icons replace words where the surface offers `search_shapes` (AWS, GCP, Kubernetes, brand marks).
- One flow direction per figure, left-to-right or top-to-bottom. Orthogonal connectors. One size per shape. Every coordinate on the 10 px grid.

## Instructions

### Step 1: write and check the spec

Write `spec.json` from the user's request. Run `python3 scripts/spec_tool.py check spec.json`. Pass condition: `0 errors`. Present the nodes and edges as a short table and apply the user's corrections to the spec, then re-run the check. On route D, skip to Step 2.

### Step 2: pick the route from the tools present

| Route | Present | Produces |
| --- | --- | --- |
| A, connector | `create_diagram` and `search_shapes` tools (claude.ai, Claude Desktop) | Inline diagram with "Open in draw.io" |
| B, local | A filesystem plus the drawio plugin and `scripts/drawio` (Claude Code) | `diagram.drawio` on disk, reviewed as PNG |
| D, from source | Route B, `~/.claude/skills/drawio-skill/`, and a request to diagram code, Terraform, compose, Kubernetes, SQL, OpenAPI, AsyncAPI, Protobuf or GraphQL, to re-sync a generated diagram, or to project several views of one model | `.drawio` plus Diagram IR JSON, reviewed as PNG |
| C, Mermaid | None of the above | `diagram.mmd` for Arrange > Insert > Mermaid in draw.io |

Content from private notes, a private repository, or data under a use agreement never takes route A, even with the connector tools present: the connector sends the diagram to a hosted endpoint. Full commands and tool arguments per route: `references/surfaces.md`.

### Step 3: generate

- **A:** call `search_shapes` for each node that has an icon, then `create_diagram` with the draw.io XML built from `references/shapes.md` and the ELK post-layout for a first draft.
- **B:** run `python3 scripts/spec_tool.py drawio spec.json > diagram.drawio` for the grid-placed skeleton, then set ports and waypoints on any edge that skips a node or shares a segment (`references/surfaces.md`). Run `python3 scripts/lint_drawio.py diagram.drawio --snap`, export a draft PNG with `scripts/drawio`, and look at it.
- **D:** run the vendor's `diagramctl.py build` with `scripts/` on `PATH`, per `references/surfaces.md`. Read the vendor reference the request needs before choosing flags.
- **C:** run `python3 scripts/spec_tool.py mermaid spec.json > diagram.mmd` and tell the user where to paste it.

### Step 4: review

Pass condition: the lint reports 0 errors, `python3 ~/.claude/skills/drawio-skill/scripts/validate.py diagram.drawio --score` reports 0 errors, and the rendered image shows no overlapping shapes, no clipped labels, no stacked connectors and one flow direction. The vendor score counts edges through shapes, crossings and overlaps, lower is better, and sees only edges with explicit waypoints; an auto-routed edge is checked in the image alone. On routes B and D, fix and re-export, at most three rounds, before replying. On route A, state that the inline render is the review step and name the two things to look for. Never reply with an unreviewed diagram on route B or D.

### Step 5: re-edit after the user changes the file

Read the saved `.drawio` and patch the cells the request names. Keep every coordinate the user set: on route A use connector routing instead of ELK, on route B leave untouched cells alone, on route D use the vendor's `sync` instead of a fresh `build`. Re-run the lint; run `--snap` only if the user asks, since it moves their cells.

### Step 6: export

Save figures where the user's instructions or the project's docs say. With neither, a repository figure goes under `docs/figures/` and a figure for a note goes in a `figures/` folder beside the note; keep the spec and the `.drawio` next to each export.

Drafts for review and final exports take different flags:

```bash
scripts/drawio -x -f png --width 2000 -o draft.png diagram.drawio          # draft: never -e
scripts/drawio -x -f svg -e --embed-svg-images -o figure.drawio.svg diagram.drawio
scripts/drawio -x -f png -e -s 2 -o figure.drawio.png diagram.drawio
python3 ~/.claude/skills/drawio-skill/scripts/repair_png.py figure.drawio.png
scripts/drawio -x -f pdf -e -o figure.drawio.pdf diagram.drawio            # LaTeX
```

The `-e` flag embeds the XML, so the exported figure reopens as editable. Every `-e` PNG goes through `repair_png.py`. Never combine `--width` with `-s`. Deliver the `.drawio` beside every export.

## Examples

**User says:** "Diagram the retrieval path: corpus gets embedded into a vector index, a query hits the index, top-k goes through the cross-encoder, and that produces the context."

Actions:
1. Spec with 6 nodes in 2 groups (Offline, Online), 3 colour roles, one labelled edge (`top-k`). Check passes.
2. Route B: `spec_tool.py drawio` gives `assets/example-retrieval.drawio` as generated; lint, export a draft PNG, review.

Result: `diagram.drawio` plus `figure.drawio.svg`, 6 nodes, labels of 1 to 3 words, legend of 3 fills.

**User says:** "Draw the services in this repository's docker-compose.yml."

Actions: route D, `diagramctl.py build docker-compose.yml --from compose --ir-output architecture.ir.json -o architecture.drawio`, lint and validate, export a draft PNG, review. Name any node-count warning in one line.

## Troubleshooting

**`spec_tool.py` warns `N nodes; target 12`**
Cause: the request describes more than one figure.
Fix: split by group boundary; the first figure shows the groups as single nodes. Keep the warning only when the user wants one figure, and say so.

**`lint_drawio.py` reports off-grid cells after a connector, ELK or Graphviz pass**
Cause: layout engines emit fractional coordinates.
Fix: `--snap` on the file, then re-run the lint; snapping is safe before the user has edited by hand.

**`scripts/drawio` exits 127**
Cause: no draw.io Desktop install was found on PATH, in the macOS app folder, or on WSL in `Program Files`, the per-user `AppData\Local\Programs`, or the registry.
Fix: install draw.io Desktop (`winget install JGraph.Draw --source winget` on Windows), or set `DRAWIO_CMD` to the executable. Without a CLI, fall back to route C and say so.

**The vendor reports `drawio` missing on route D**
Cause: the command ran without `scripts/` on `PATH`.
Fix: prefix the command with `PATH="${CLAUDE_SKILL_DIR}/scripts:$PATH"`.

**The user's edits are lost after an AI revision**
Cause: ELK, Arrange > Layout, or a fresh route D `build` re-placed every node.
Fix: revert to the user's file, patch cells individually, use connector routing on route A and `sync` on route D.

## References

- `references/spec-format.md`: the spec JSON fields, limits and an example; open when writing a spec.
- `references/shapes.md`: draw.io style strings per node type, the palette, container, edge and legend conventions, default sizes; open when writing XML.
- `references/surfaces.md`: exact tool arguments and CLI commands per route, export flags, the route D commands, and setup for the CLI, Graphviz and Mermaid; open at Step 2 or when a tool is missing.
- `scripts/drawio`: the draw.io CLI resolver; run `scripts/drawio --version` to confirm it finds an install.
- `assets/example-retrieval.drawio` and `assets/example-retrieval.spec.json`: a figure that passes both scripts; open as the style reference.
