# Profile

One user's values for the research skill. `SKILL.md` holds no personal values. Keep your own copy at `~/.claude/toolkit/profiles/research.md`: when that file exists it is read in place of this one, and a plugin update never overwrites it.

- **Report folder:** `~/research-reports/`. Keep it outside any folder with a `CLAUDE.md` above it: Claude Code loads the instruction files above every file an agent touches, which would put your instructions into agents that read untrusted pages. The plugin hook reads this line too and holds the research agents to this folder.
- **Project subfolder:** reports go in `<report folder>/<project>/`, one file per query named `YYYYMMDD-<slug>.md`, where `<project>` is the top folder name of the git repository the session works in, or `general` outside one.
- **Call caps:** tier 1 `10`, tier 2 `40`, tier 3 `15`, tier 4 `15`. Searches plus fetches per research agent; the plugin hook denies the call past its tier's cap.
