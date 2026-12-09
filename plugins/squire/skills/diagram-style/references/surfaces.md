# Routes by surface

Detect the route from the tools in the session, never from what the user says the surface is. Content drawn from private notes, a private repository, or anything under a data-use agreement takes route B (or C) even when the connector tools are present: route A sends the diagram to a hosted endpoint.

## Route A: draw.io connector (claude.ai web, Claude Desktop, mobile)

Tools: `search_shapes`, `create_diagram`, `get_drawio_reference`. The connector renders inline and offers "Open in draw.io".

1. For each node with an `icon` in the spec, call `search_shapes` with the query and take the first style string that matches the vendor and resource. Record it in the spec so a revision reuses it.
2. Build the XML from `references/shapes.md` with nodes on a rough grid. Call `create_diagram` with that XML and the ELK post-layout option (`postLayout: "elk"` at the time of writing; read the tool's own schema, the names move between connector versions).
3. On a revision after the user has arranged nodes in draw.io, pass the routing option (`routing: "libavoid"`) instead of ELK. ELK discards every vertex position; libavoid keeps positions and reroutes connectors.
4. `create_diagram` also accepts Mermaid. Use XML for anything with groups, icons or roles; use Mermaid only for a quick sequence or state diagram.

The connector cannot read the user's edits back. For a revision of an edited diagram, ask the user to paste the file's XML or attach the `.drawio`.

The hosted endpoint receives the diagram content. For unpublished work, the user can self-host `jgraph/drawio-mcp` and point the connector at it.

## Route B: Claude Code with the drawio plugin and the draw.io Desktop CLI

The plugin (`drawio@drawio`) handles XML generation and loads on any diagram request. Install it once with `claude plugin marketplace add jgraph/drawio-mcp`, then `claude plugin install drawio@drawio`. This skill adds the spec, the lint, and the review loop.

Write `diagram.drawio` next to the document it illustrates (`docs/figures/` or `assets/` in the repository). Then:

```bash
python3 scripts/lint_drawio.py diagram.drawio --snap                              # pass: 0 errors
python3 ~/.claude/skills/drawio-skill/scripts/validate.py diagram.drawio --score  # pass: 0 errors
scripts/drawio -x -f png --width 2000 -b 20 -o draft.png diagram.drawio
```

View `draft.png`. Check overlap, clipped labels, stacked connectors, one flow direction. Fix the XML, re-run the three commands, at most three rounds.

Export for the document:

```bash
scripts/drawio -x -f svg -e --embed-svg-images -b 10 -o figure.drawio.svg diagram.drawio
scripts/drawio -x -f png -e -s 2 -o figure.drawio.png diagram.drawio
python3 ~/.claude/skills/drawio-skill/scripts/repair_png.py figure.drawio.png
scripts/drawio -x -f pdf -e -o figure.drawio.pdf diagram.drawio      # LaTeX
```

`-e` embeds the XML; `-s` scales raster output; `--width` fixes it; `-b` sets the border in pixels. A draft for review never takes `-e`, `--width` and `-s` never appear together, and every `-e` PNG goes through `repair_png.py`. Mermaid to PNG with `-e` in one step is broken in the CLI; convert to `.drawio` first.

Start from the generated skeleton: `python3 scripts/spec_tool.py drawio spec.json > diagram.drawio`. It places each group as a lane on the 10 px grid, centres every node on an 80 px slot, and gives each cross-lane edge facing exit and entry points. Members run along the flow when most edges stay inside a group, and across it otherwise. An edge that skips over a node inside one lane, or two edges sharing a segment, still need hand-set `exitX`/`entryX` constraints and `<Array as="points">` waypoints on the grid.

The CLI runs ELK in place: `scripts/drawio -x -f xml --layout '[{"layout":"elkLayered","config":{"elk.direction":"RIGHT","elk.hierarchyHandling":"INCLUDE_CHILDREN"}}]' -o diagram.drawio diagram.drawio`, or a preset (`horizontalFlow`, `verticalFlow`, `organic`). ELK suits an ungrouped graph. On a grouped figure it staggers group heights, moves the legend among the nodes, and writes `grid="0"`, so the skeleton plus hand ports beats it there; after ELK, re-place the legend, set `grid="1"`, and run `--snap`. draw.io Desktop 32.5.5 rejects `--layout libavoid`, the orthogonal re-router the drawio plugin documents. A hand-written figure over roughly 15 nodes goes through the vendor's `autolayout.py` instead; read `~/.claude/skills/drawio-skill/references/autolayout.md` before passing a `--layout` value.

`validate.py --score` checks only edges with explicit waypoints. An auto-routed edge through a node scores 0, so the rendered draft stays the check for every edge without waypoints.

`scripts/drawio` finds the CLI on every platform: `$DRAWIO_CMD`, a native `drawio` on `PATH`, the macOS app, then on WSL the Windows `draw.io.exe` in `Program Files`, the per-user `AppData\Local\Programs`, or the registry. On WSL it rewrites absolute Linux path arguments with `wslpath -w`, since a Windows exe resolves `/x` against the drive of the working directory. `scripts/drawio --version` prints the version when an install is found and exits 127 when none is.

## Route D: source-derived diagrams through the vendored drawio-skill

`~/.claude/skills/drawio-skill/` is Agents365-ai's drawio-skill, MIT, installed by `npx skills add Agents365-ai/drawio-skill -g -a claude-code --copy`. Never edit it; `npx skills update` replaces the folder. This skill runs its scripts by path. `/drawio-skill` stays user-invoked for the vendor's own workflow.

Use route D for a diagram derived from code, Terraform, compose, Kubernetes, SQL, OpenAPI, AsyncAPI, Protobuf, GraphQL or CI config; for a revision that must keep a hand-tuned layout across a structural change; and for several views of one model. The vendor's scripts find the CLI with `shutil.which("drawio")`, so every vendor command that can export runs with `scripts/` on `PATH`:

```bash
V=~/.claude/skills/drawio-skill/scripts
B="<this skill's directory>/scripts"   # -- the path SKILL.md names
PATH="$B:$PATH" python3 $V/diagramctl.py doctor --probe          # pass: "native_export": true
PATH="$B:$PATH" python3 $V/diagramctl.py build ./infra --from terraform --group \
  --ir-output architecture.ir.json -o architecture.drawio
PATH="$B:$PATH" python3 $V/diagramctl.py sync architecture.drawio ./infra --from terraform \
  -o architecture.next.drawio
PATH="$B:$PATH" python3 $V/diagramctl.py views architecture.ir.json \
  --views executive,system,deployment,dataflow,security -o views.drawio
```

`--from` takes `auto`, `compose`, `k8s`, `terraform`, `sql`, `openapi`, `asyncapi`, `proto`, `graphql`, `ci`, `python`, `pyclasses`, `javascript`, `go`, `rust`, `graph`, `ir` or `drawio`. `sync` writes a separate output and keeps retired cells as faded elements; pass `--prune` only when the user asked for deletion.

Read the one vendor reference the request needs, under `~/.claude/skills/drawio-skill/references/`: `diagram-ir.md` for build, sync and views; `semantic-workflows.md` for query, test, review and what-if; `live-infra.md` for a running cluster or stack; `toolbox.md` for the focused scripts (`c4.py`, `tubemap.py`, `drawio2pptx.py` and the rest).

After generation, apply Step 4 of `SKILL.md`. A source-derived figure keeps its node count; the lint warns and the warning is named to the user. Edge and group limits, the grid, and the palette still hold.

## Route C: none of the routes above

```bash
python3 scripts/spec_tool.py mermaid spec.json > diagram.mmd
```

Give the user `diagram.mmd` and the paste path: draw.io, Arrange > Insert > Mermaid, which renders native, restylable draw.io shapes. Regenerating from Mermaid later keeps styles and resets geometry, so hand-layout work waits until the structure is final.

Mermaid has no icon support and no colour legend beyond `classDef`; say so when the spec carries icons.

## Setup

Detect what this machine has rather than asking: `claude plugin list` shows the `drawio@drawio` plugin, `~/.claude/skills/drawio-skill/` holds the vendored drawio-skill that route D needs, and the session's tools show the draw.io connector.

- **draw.io CLI:** draw.io Desktop, wherever it is installed. `scripts/drawio` finds an install on `PATH`, the macOS app, or a Windows install seen from WSL; set `DRAWIO_CMD` to any other path. On Windows the per-user install from `winget install JGraph.Draw --source winget` works from WSL. The Microsoft Store build does not: its exe under `WindowsApps` returns `Permission denied` and registers no command alias.
- **Graphviz:** `dot` on `PATH` (`sudo apt install graphviz` on Debian or Ubuntu), used by route D and the vendor's `autolayout.py`.
- **Mermaid renderer:** `npx -y @mermaid-js/mermaid-cli@11.4.2 -i figure.mmd -o figure.svg -c config.json -p puppeteer.json`. When the Chrome that puppeteer downloads closes every page and the run times out, point `puppeteer.json` at a working build: `{"pipe": true, "executablePath": "<path to chrome>"}`. `"htmlLabels": false` at the top level of the `-c` config, not only under `flowchart`, gives plain `<text>` labels, which an `<img>`-embedded SVG needs. Pass: the SVG contains no `foreignObject`.

## What never happens on any route

- An SVG or PNG as the only deliverable.
- A node label written as a sentence.
- Hand-placed coordinates that skipped the lint.
