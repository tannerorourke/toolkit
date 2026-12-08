# Profile

One machine's install paths and figure locations. `SKILL.md` and the other references hold no machine values. Keep your own copy at `~/.claude/toolkit/profiles/diagram-style.md`: when that file exists it is read in place of this one, and a plugin update never overwrites it.

- **Siblings installed:** the `drawio@drawio` plugin; the vendored drawio-skill at `~/.claude/skills/drawio-skill/`, which route D needs; the draw.io connector on claude.ai. List the ones this machine has.
- **draw.io CLI:** draw.io Desktop, wherever it is installed. `scripts/drawio` finds an install on `PATH`, the macOS app, or a Windows install seen from WSL; set `DRAWIO_CMD` to any other path. On Windows the per-user install from `winget install JGraph.Draw --source winget` works from WSL. The Microsoft Store build does not: its exe under `WindowsApps` returns `Permission denied` and registers no command alias.
- **Figure locations:** repository figures under `docs/figures/` or `assets/`. A figure for a note goes in a `figures/` folder beside the note, with the spec and the `.drawio` kept next to the export. Replace with your own locations.
- **Graphviz:** `dot` on `PATH` (`sudo apt install graphviz` on Debian or Ubuntu), used by route D and the vendor's `autolayout.py`.
- **Mermaid renderer:** `npx -y @mermaid-js/mermaid-cli@11.4.2 -i figure.mmd -o figure.svg -c config.json -p puppeteer.json`. When the Chrome that puppeteer downloads closes every page and the run times out, point `puppeteer.json` at a working build: `{"pipe": true, "executablePath": "<path to chrome>"}`. `"htmlLabels": false` at the top level of the `-c` config, not only under `flowchart`, gives plain `<text>` labels, which an `<img>`-embedded SVG needs. Pass: the SVG contains no `foreignObject`.
