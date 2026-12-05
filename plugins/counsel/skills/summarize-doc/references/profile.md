# Profile

One user's values for the summarizer. `SKILL.md` holds no personal values. Keep your own copy at `~/.claude/toolkit/profiles/summarize-doc.md`: when that file exists it is read in place of this one, and a plugin update never overwrites it.

- **Synced destinations.** Name any folder that syncs to a cloud service (a notes vault, a shared drive), so the clinical destination rule applies to anything written there.
- **Credentialed data.** Name any dataset you hold under a data use agreement (for example MIMIC-IV under the PhysioNet Credentialed Health Data Use Agreement), what your output may contain (aggregate statistics only, say), and the file that holds the rule.
- **Knowledge base.** If your notes use a fixed tag vocabulary, name it here. Output destined for such a note follows your note-writing voice, never the taxonomy in `output-formats.md`.
