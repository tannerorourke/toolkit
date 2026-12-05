# Profile

One user's values for skill authoring. `SKILL.md` holds no personal values. Keep your own copy at `~/.claude/toolkit/profiles/create-skill.md`: when that file exists it is read in place of this one, and a plugin update never overwrites it.

- **Global skills:** `~/.claude/skills/`. Name the one place a skill is edited, and how an edit reaches your other machines and hosts.
- **Project barrier:** a project-local skill lives in its repository, so it never references a path or a record outside that repository. Name any private store your skills must never cite.
- **Personal values in shareable skills** go in that skill's `references/profile.md`, never in `SKILL.md`.
- **Skills table:** none is kept. Step 7's registration is skipped until one exists.
- **User-invoked skills** set `disable-model-invocation: true`.
