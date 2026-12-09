---
name: run-wsl
description: Run a command on this machine under a memory cap, measuring peak RSS first, and detached when it will outlive the turn, with a launcher-written exit line and a pid. Use when about to launch any local command that could plausibly use heavy RAM or GPU (training, dataset builds, extraction, embedding, long test suites) or that could run long enough to leave a turn hanging, and any command the user wants run in the background locally. A ceiling hit can kill the whole VM, so the cap wraps the command itself and cannot be added after launch. Monitoring it afterwards is the monitor-proc skill; a rented node is ssh.
metadata:
  author: Tanner O'Rourke
  version: 0.4.0
---

# Local run

Hitting the VM's memory ceiling can kill the entire VM, every open terminal included, not the offending process. Any command that can use heavy RAM or GPU runs under a memory cap. The cap and the per-job swap are plugin options the user sets in `/config` (`75%` of physical memory and `2G` by default, which stand in when the values below show unsubstituted):

```bash
systemd-run --user --scope -p MemoryMax=${user_config.memory_cap} -p MemorySwapMax=${user_config.job_swap} choom -n 1000 -- <cmd>
```

Measure peak RSS with `/usr/bin/time -v` before launching a new workload at full scale. `MemorySwapMax` bounds one job's share of the VM's swap pool, not the pool itself; keep it small so jobs die promptly and avoid thrashing.

A command that will outlive the turn is launched detached, so it carries the exit line and pid the `monitor-proc` skill needs:

```bash
# Detached; appends '[local_cmd] NAME exit N'; pid in ~/.run-wsl/NAME.pid; log default dump/logs/NAME.log
MEM=${user_config.memory_cap} SWAP=${user_config.job_swap} bash "${CLAUDE_SKILL_DIR}"/scripts/local_cmd.sh NAME '(COMMAND && echo "OK NAME" || echo "FAIL NAME") 2>&1'
```

`LOG=<path>` overrides the log location; the project's `dump/logs/` is the default and the right place. The outcome echo goes inside the same wrapper as the command, so `OK NAME` or `FAIL NAME` lands in the log the watch reads. A foreground command that finishes within the turn needs only the cap, not the launcher.

Then write the resume recipe (name, log, watch command, next step) into the project's status note and hand off to `monitor-proc`.
