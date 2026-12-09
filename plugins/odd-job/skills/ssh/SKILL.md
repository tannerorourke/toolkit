---
name: ssh
description: Gain and keep access to a rented Ubuntu node (any box with a public IP) through a sidecar ssh alias the user owns, push its environment, set up the repo there, launch commands inside tmux, and tear the node down. Use when the user says "spin up the node", "give yourself access", "node is up at" an IP, "set up the environment on the node", hits "Permission denied (publickey)" or an ssh-add passphrase problem, or needs a command run on the node. Monitoring a launched job is the monitor-proc skill. Never reads local or node secrets.
metadata:
  author: Tanner O'Rourke
  version: 0.3.0
---

# Node access

One node, one ssh alias the user owns, one tmux session per job. This session drives the node through `ssh ALIAS '...'`, never through an interactive shell, so every action is a command with an exit code and a log line. The core is access; everything after it is a task the user hands over.

## Critical

- **`~/.ssh/config` is the user's.** One Host block per node role. The only edit this session ever makes is the `HostName` line, and only after the user hands over an IP and says to set it (`scripts/node_access.sh --set-ip`). Never add, remove, or rewrite a block.
- **The alias is whatever the user names.** "ssh lambda" or "use xyz_host" fixes it for the session. If no alias is named, ask; do not guess.
- **Batch ssh cannot type a passphrase.** A passphrase-protected key must sit in the agent, loaded once per boot. The fix is always the user running `ssh-add KEY` in a real terminal, never through the `!` prefix, which has no tty.
- **Secrets travel by pipe, never by transcript.** They live in a local per-alias file the user owns, `~/.config/gpu-shell/ALIAS.env` (the directory keeps this name for compatibility), and `scripts/push_env.sh` moves it to the node. Never `cat` an env file, never echo a value, never paste one into a command; every script here prints variable names only.
- **Long jobs run inside tmux on the node.** An `ssh ALIAS 'python ...'` dies with the connection. Launch with `scripts/node_cmd.sh`.
- **Terminate, do not stop.** A stopped cloud instance still bills. Teardown ends with the user terminating in the console and this session confirming the alias no longer connects.

## Default assumptions

Follow these on a rented node unless the user says otherwise.

- **One GPU job at a time.** A second GPU process waits until the training pane is idle, or runs between runs. A probe for the next tier runs right before that tier, on a free card. Two CUDA processes share a card with no reservation, and a trainer's memory grows at evaluation and at checkpoint export.
- **A fix a node's run needs stays on the node.** Make it on the node's working copy, on its own branch, and leave the local clone as it is. Report the node-side diff in the recap so the user can port it.

## First-time setup and checks

Once per machine, and again whenever access misbehaves. Everything except the IP is set up here so that each later instance costs the user one `HostName` edit.

```bash
bash "${CLAUDE_SKILL_DIR}"/scripts/local_check.sh ALIAS
```

One line per check, `OK` or `FAIL` with the fix, then the public key line. What it checks and what the user does when a line fails:

| Check | User action on FAIL |
| --- | --- |
| `~/.ssh` 700, `config` 600, key 600 | the printed `chmod` |
| `Host ALIAS` block exists with `HostName`, `User`, `IdentityFile` | the user writes the block; `ForwardAgent yes` for git over the agent, `ServerAliveInterval 30`, optional `LocalForward` for TensorBoard |
| key and `.pub` exist | the printed `ssh-keygen` |
| passphrase key: agent holds it | `ssh-add KEY` in a real terminal, once per boot; a login script that loads keys into the agent (a `keychain` line in `~/.bashrc`, for one) never loads a node key |
| `~/.config/gpu-shell/ALIAS.env` exists, mode 600 | optional; the user writes `export NAME=value` lines there, or a project script builds it from the user's secret store; the directory keeps the name `gpu-shell`, as does `~/.gpu-shell/` on the node |

The public line at the end goes to the provider once (Lambda: the SSH Keys page, then chosen at launch). With that done, every new instance trusts the key at boot and there is nothing to paste on the node.

## Step 1: Accessing the node

Ask which alias if the user has not named one. 

If the user gives an IP, confirm that editing the existing `HostName` IP (via `node_access.sh`) is approved, then:

```bash
bash "${CLAUDE_SKILL_DIR}"/scripts/node_access.sh --set-ip ALIAS IP
bash "${CLAUDE_SKILL_DIR}"/scripts/node_access.sh ALIAS
```

*Note:* If the user says the IP is already in place, run only the second line (Reads `HostName`, `User`, `IdentityFile` from the alias, confirms the key fingerprint is in `ssh-add -l`, re-pins the host key via `ssh-keygen -R` then `ssh-keyscan`, tests `ssh -o BatchMode=yes ALIAS true`, and prints GPU, disk, CPU, RAM, tmux sessions, and the home listing). Pass condition: the `OK ssh ALIAS` line.

| Exit | Meaning | Fix |
| --- | --- | --- |
| 1 | no Host block, or key file is missing | run `local_check.sh` |
| 3 | key not in the agent | the user runs the printed `ssh-add` in a real terminal, then rerun |
| 2 | node rejects the key, or keyscan failed | node is still booting (wait a minute), or wrong provider key was picked at launch; the script prints the public line to append to `~/.ssh/authorized_keys` on the node |

## Step 2: Accessing environment variables

*Do not complete this step until you foresee/come across a task requiring environment variables (API tokens, bucket credentials, artifact paths, etc.).* EV's are usually required if cloud storage providers or gated repositories are involved.

Jobs launched by this session run in fresh shells and cannot see an `export` typed in the user's window. When environment variables are suspected to be needed for you to perform a task, ask the user once how they would like to handle the environment, and follow based on the user's direction:

1. *If the user denies/does-not-answer approval to run credential'ed commands*: Note your assumption that they will export each required credential in their session window. Complete what you can without the EVs - be helpful and provide the commands to run where applicable.
2. If the user grants approval to run credential'ed commands, two options:

  - *Try first:* Run `push_env.sh`. It writes `~/.sidecar_env` on the node (mode 600) and inserts one line at the top of the node's `~/.bashrc`, above Ubuntu's interactive guard. This allows login shells, tmux sessions, and batch `ssh ALIAS '...'` commands all inherit the exports, opens a fresh connection, and reports which names that shell sees; `OK env live` is the pass condition:

    ```bash
    bash "${CLAUDE_SKILL_DIR}"/scripts/push_env.sh ALIAS
    ```

  - *Backup:* when there is no local file: Request the user writes `~/.sidecar_env` on the node themselves, and `node_cmd.sh` sources it on session start even if `.bashrc` does not. If they exported in their shell already, the line for them to run there is `printenv | grep -E '^(PREFIX_)' | sed 's/^/export /' > ~/.sidecar_env && chmod 600 ~/.sidecar_env`. Confirm names only: `ssh ALIAS 'grep -o "^export [A-Z_0-9]*" ~/.sidecar_env | sed "s/export //" | tr "\n" " "'`.

**IMPORTANT:** No matter the means, never read an environment variable directly. Do not offer to complete for them.

## Tasks

Tasks can vary. Complete as normal. Below are specific instructions for common tasks performed.

### Environment Setup

Clone the repository under discussion and follow its own install instructions; the skill carries none. Check what the user already did before redoing it: `ssh ALIAS 'cd REPO && git log --oneline -1 && git status -sb'`. `ForwardAgent` lets the clone use the user's GitHub key from the same agent; a `Permission denied` on clone is the same `ssh-add` fix as Step 1.

Typical shape:

```bash
ssh ALIAS 'git clone git@github.com:USER/REPO.git 2>/dev/null || (cd REPO && git fetch && git status -sb)'
ssh ALIAS 'cd REPO && git checkout BRANCH && INSTALL COMMANDS && python -c "import torch; print(torch.cuda.is_available())"'
```

Pass condition: the project's own smoke test, run with `~/.sidecar_env` sourced.

The install line and the per-run commands live in the project's own docs or runbook, never in this skill. Read those first.

### Launching under tmux

```bash
# Creates the tmux session if absent (repo cd, venv, sidecar env), pipes the pane to ~/.gpu-shell/SESSION.pane
# on the node, refuses if the session is still running something (exit 4; FORCE=1 overrides), then sends
# '{ COMMAND; }; echo "[node_cmd] SESSION exit N"' so the job always ends with a terminal line.
REPO=REPO bash "${CLAUDE_SKILL_DIR}"/scripts/node_cmd.sh ALIAS SESSION 'COMMAND'
```

The commands themselves come from outside this skill: the project's runbook, notes, or the user's message.

Conventions: one session per job kind (`build`, `train`); the command and its outcome echo go inside one `tee`, `(COMMAND && echo "OK NAME" || echo "FAIL NAME") 2>&1 | tee logs/NAME.log`, so the outcome line lands in the log the watch reads. `COMMAND | tee LOG && echo OK` puts the OK only on the pane and the watch never sees it. A project's own runner usually prints per-stage outcomes already; wrap the whole runner in one `tee` and pass its final marker to the watch.

Once launched, hand the job to the `monitor-proc` skill before leaving it.

## Artifacts and teardown

Before the user terminates the node, check on the below, in order:

1. **Outputs are off the node.** Look for the project's cloud sync step (the bucket and the push command are likely named in its runbook) and confirm it ran; otherwise perform/instruct to run. 
  - Data goes to the bucket the project's docs name, usually through repo-written code or `rsync`, and comes back to local from the bucket, never straight from the node.
2. **Check for code changes** `ssh ALIAS 'cd REPO && git status --short'`. Suggest resolution if any exist.
3. **Check no task remains.** `ssh ALIAS 'tmux ls'` shows nothing running that anyone still wants.
4. **Disarm.** `TaskStop` every watch and `CronDelete` the fail-safe cron (`CronList` shows it).

Once the user has terminated the instance, run:

```bash
# refuses while the node still answers, then drops the stale host key
bash "${CLAUDE_SKILL_DIR}"/scripts/node_access.sh --teardown ALIAS
```

## Reference Commands

- GPU health without a log: `ssh ALIAS nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader`.
- Last screen of a session: `ssh ALIAS 'tmux capture-pane -pt SESSION -S -40'`.

## Examples

**User says:** "Node is up at 203.0.113.7 under lambda, give yourself access."

`node_access.sh --set-ip lambda 203.0.113.7` after confirming that is the only edit, then `node_access.sh lambda`. On exit 3 relay the `ssh-add` line and wait; on exit 2 wait a minute and retry, then relay the public line; report the GPU line when it passes. Then `push_env.sh lambda` if the job needs credentials.

## Troubleshooting

**`Permission denied (publickey)` although `ssh -v` shows `Server accepts key`**
Cause: the node trusts the key but the private half is passphrase-encrypted and batch mode cannot decrypt it. The agent does not hold it.
Fix: `ssh-add KEY` in a real terminal, once per boot. Never add the node key to a login script that loads keys into the agent, such as a `keychain` line in `~/.bashrc`: a rented node's key stays out of every session that does not need it. `local_check.sh` verifies the agent holds the node key.

**`Permission denied (publickey)` and `ssh -v` never shows `Server accepts key`**
Cause: the node does not trust the key, or it is still booting and cloud-init has not written `authorized_keys`.
Fix: wait a minute and rerun `node_access.sh`; if it persists, append the printed public line on the node, and register the key with the provider so the next instance trusts it at launch.

**`ssh_askpass: exec(/usr/bin/ssh-askpass): No such file or directory`**
Cause: `ssh-add` was run through the `!` prefix, which has no tty, so it tried a GUI prompt.
Fix: run it in a separate terminal window. A shared agent, such as one `keychain` starts, serves this session too.

**`bind [127.0.0.1]:PORT: Address already in use`**
Cause: a plain `ssh ALIAS` from here while the user's own session holds a `LocalForward`. Harmless, the command still runs.
Fix: the bundled scripts already pass `ClearAllForwardings=yes`; add it to ad hoc `ssh ALIAS` calls that print it.

**`Host key verification failed`**
Cause: a new instance reused an IP with a different host key.
Fix: `node_access.sh` re-pins on every run; it calls `ssh-keygen -R IP` first.

**A job cannot find its credentials although the user exported them**
Cause: the export lives in the user's interactive shell; every shell started from here is fresh.
Fix: `push_env.sh ALIAS` as in Step 1. If `fresh batch shell sees: none` after the push, the node's bash does not source `.bashrc` for remote commands (non-Ubuntu); `node_cmd.sh` still sources `~/.sidecar_env`, so tmux jobs work, and ad hoc `ssh ALIAS` commands should start with `. ~/.sidecar_env &&`.

**`node_cmd.sh` exits 4, session busy**
Cause: the previous command in that session is still running; typing over it would queue keystrokes into its stdin.
Fix: wait for its end line, use another session name, or `FORCE=1` when the user has said to type over it.

**Job dies when the ssh session drops**
Cause: launched outside tmux.
Fix: always `node_cmd.sh`; a project runner that refuses to start outside tmux is doing the same job.
