# Profile

Conventions for node work. Replace the values for your own setup; `SKILL.md` holds none.

- **Env file generator:** a script in your project (for example `scripts/env.sh`) that builds `~/.config/gpu-shell/ALIAS.env` from your secret store. The env directory and the node's `~/.gpu-shell/` state directory keep the name `gpu-shell`.
- **Per-project commands:** the install line and the per-run commands live in the project's own docs or runbook, never in this skill. Read those first.
- **Data:** data goes to the project's storage bucket (name it here), usually through repo-written code or `rsync`. Retrieving files to local is done from the bucket to local.
