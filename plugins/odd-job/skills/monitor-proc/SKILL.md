---
name: monitor-proc
description: Watch a process that runs unattended, locally or on a node, until it ends, and prove it is still alive the whole time. Use whenever a job will outlive the turn or the user leaves ("I'm going to bed", "run it and gate it yourself", "monitor the run", "hand off the build", "keep an eye on it"), and when taking control back of a job someone else launched. Needs a job launched with an exit line (run-wsl or ssh); covers the Monitor watch, the fail-safe cron, the state-to-action table, the resume block, and handing control back.
metadata:
  author: Tanner O'Rourke
  version: 0.3.0
---

# Watch job

A process left running unattended is handed off only when three things hold, locally or on a node. **Never assume silence from a watcher is evidence a job is still running.**

1. **The job ends with a line the launcher wrote, not the job.** `local_cmd.sh` and `node_cmd.sh` wrap the command so `[local_cmd] NAME exit N` or `[node_cmd] SESSION exit N` lands in the log regardless of what the command prints or where it tees.
2. **The watcher proves liveness on its own.** `local_watch.sh` probes the pid, `node_watch.sh` probes the pane's shell for a child; both heartbeat on a fixed period and fire once when the run passes the estimate given to the user (`EXPECT_MIN`). Their first event, `[watch] armed`, proves the plumbing; the job is unattended only after it has arrived.
3. **A second channel wakes the session on a schedule.** A 30-minute session cron runs `local_job_check.sh` or `node_check.sh` and acts on the state line: re-arm a dead watcher, run the queued next step or teardown checks when the job has ended, push-notify on anything anomalous. Disarm it when the job is closed out.

At launch, write the resume recipe (session or name, log, watch command, next step) into the project's status note, so a session that dies mid-run leaves a record.

## Critical

- **Silence is never success.** A watch must know the job ended independently of anything the job prints: `node_watch.sh` in session mode reads the pane transcript, ends on the exit line `node_cmd.sh` appends, and reports a pane whose shell has no child as `idle`. Its first event, `[watch] armed`, proves the plumbing; do not leave a job unattended until it has arrived.
- **The user can take control at any moment.** `tmux attach -t SESSION` on the node is theirs; before they do, stop every Monitor here (`TaskStop`) so two readers do not fight over the same pane.

## Local job

Watch, one persistent Monitor per job:

```bash
# Events: OK/FAIL/SKIP lines, Traceback/Killed/OOM/No space left, EXTRA_REGEX markers, '[watch] alive' every
# HEARTBEAT_MIN, one '[watch] past expected finish' at EXPECT_MIN. Ends on the exit line, or '[watch] NAME idle'
# when the pid is gone with no terminal line. Interval: 120s for training, 300s for data builds.
EXPECT_MIN=UPPER_ESTIMATE_MIN bash "${CLAUDE_SKILL_DIR}"/scripts/local_watch.sh NAME 120 'EXTRA_REGEX' ['END_REGEX']
```

Fail-safe wake, from the session cron:

```bash
bash "${CLAUDE_SKILL_DIR}"/scripts/local_job_check.sh NAME ['END_REGEX']
# watch=alive|dead proc=busy|idle end=yes|no quiet=<min since the log grew> last="<line>"
```

Act on it with the same table as the node case below (`proc` stands in for `pane`). `LOG=<path>` overrides the log location for all three scripts; the project's `dump/logs/` is the default and the right place.

## Node job

### Watch

Whenever initiating a long-running process, or requested to monitor a process by the user, always guard for failures using the below script. Any custom script should be suitably effective. The below script sets **one monitor per job** on the below poll, which tails the remote log over ssh every N seconds and emits only new lines that match an outcome, a failure signature, or a progress marker:

```bash
# Session mode: reads the pane transcript node_cmd.sh pipes, so it sees everything the job prints wherever
# it was teed. Events: OK/FAIL/SKIP lines, Traceback/Killed/CUDA out of memory/MemoryError/No space left,
# EXTRA_REGEX progress markers, '[watch] alive' every HEARTBEAT_MIN (default 60), one '[watch] past expected
# finish' when EXPECT_MIN elapses. Ends on '[node_cmd] SESSION exit N' (or END_REGEX), or on '[watch] SESSION
# idle' when the pane's shell has no child and no terminal line came: a crash, a kill, a wrong path.
# Interval: 120s for training, 300s for data builds. Persistent Monitor; TaskStop when the end line lands.
EXPECT_MIN=UPPER_ESTIMATE_MIN bash "${CLAUDE_SKILL_DIR}"/scripts/node_watch.sh ALIAS SESSION 300 'EXTRA_REGEX' ['END_REGEX']
```

A target with a `/` is read as a log path instead (ends on the first `OK `/`FAIL ` line, no liveness probe); use it only for a job this session did not launch. A multi-stage runbook prints one OK per stage, so pass its final marker as `END_REGEX`, e.g. `'^ALL DONE$|^FAIL '` when the runbook stops at the first failing stage; the appended exit line still ends the watch if the marker never comes.

Rules: the first event must be `[watch] armed ... busy=1` before the job is left alone; set `EXPECT_MIN` to the top of the estimate you gave the user so overrunning is an event, not a memory; when a heartbeat says `busy=0` or the count of new lines stops moving for hours, capture the pane.

### Fail-safe wake

The watch is a process and can die silently (VM sleep, ssh hang, Monitor auto-stop, session restart). Arm a second channel that shares nothing with it: a session cron (`CronCreate`, every 30 min on an off-minute such as `13,43 * * * *`) whose prompt runs the check and acts on the state:

```bash
bash "${CLAUDE_SKILL_DIR}"/scripts/node_check.sh ALIAS SESSION ['END_REGEX']
# watch=alive|dead node=up|down pane=busy|idle|none pipe=on|reopened end=yes|no quiet=<min since last output> last="<line>"
```

`pipe` is the pane transcript pipe; the check and the watch both re-open it if something closed it, and `last` is read from the live pane so it stays truthful either way.

| State | Action |
| --- | --- |
| watch alive, pane busy | nothing; reply with one line at most |
| watch dead, pane busy | re-arm the watch in session mode, note it |
| pane idle, end=yes | run the queued next step through `node_cmd.sh`, else the teardown checks; `PushNotification` |
| pane idle, end=no | capture the pane; `PushNotification` with the last lines |
| node down | `PushNotification`; do not re-pin or relaunch blindly |
| past `EXPECT_MIN`, still busy | `PushNotification` once, keep going |
| quiet grows for hours while busy | capture the pane and judge whether the stage is silent by nature |

The cron prompt must be self-contained (alias, session, end regex, the next step or "none", this table), because it fires with no other context. Session crons expire after 7 days and die with the session; re-arm after any restart, using the resume block. Delete the cron in teardown.

If the project defines a gate: Read the metric the runbook names on the outcome, compare with the previous run, state continue or stop in one line, and launch the next command only after the user's go unless they said to run unattended.

### Hand control back, and take it again

Handing back: stop every Monitor (`TaskStop`), tell the user the session name and `tmux attach -t SESSION`. Taking over again: `ssh ALIAS 'tmux ls'` to see what runs, capture the pane for the last screen, then re-arm the watch; it starts at the current end of the transcript and reports a job that already ended. Never send keys to a session the user is attached to without saying so; `node_cmd.sh` refuses a busy session unless `FORCE=1`.

## Closing out

When the job has ended: `TaskStop` every watch and `CronDelete` the fail-safe cron (`CronList` shows it), then run the queued next step or the teardown checks in `ssh`. Leave the outcome and the log path in the project's status note.

## Examples

**User says:** "Hand off the dataset build and watch it."

Read the project's runbook for the build command and its progress markers. Launch through `ssh` (`REPO=my-repo node_cmd.sh lambda build '(COMMAND && echo "OK build" || echo "FAIL build") 2>&1 | tee logs/build.log'`), then a persistent Monitor on `node_watch.sh lambda build 300 'MARKER_REGEX'`, then the fail-safe cron.

**User says:** "I'm going to bed, run the ladder of runs and gate it yourself."

Launch rung 1 through the project's runner, monitor at 120 s, on `OK` read the gate metric the runbook names, launch the next rung only if it passes; on `FAIL` capture the pane, stop, and leave a one-paragraph note in the project's status note.

## Troubleshooting

**Monitor emits nothing for a long time**
Cause: in session mode this cannot last past `HEARTBEAT_MIN`; no heartbeat means the Monitor itself died (check `/tasks`) or the poll is failing (`[watch] ssh failed` lines). In log mode the log may not be written (job crashed before `tee`, wrong path).
Fix: re-arm in session mode; capture the pane.

**`[watch] SESSION idle` with no terminal line**
Cause: the job ended outside `node_cmd.sh` (typed by the user, or an older launch without the exit line), crashed before printing, or was killed.
Fix: the event carries the last lines; capture the pane for more, then relaunch through `node_cmd.sh`.

**Transcript stopped growing while the job runs**
Cause: `tmux pipe-pane -o` toggles: it opens a pipe when none exists and closes one that does, so a second call on the same session silently ends the transcript.
Fix: the scripts guard on `#{pane_pipe}` and never pass `-o`; the watch and the check re-open a closed pipe and say so. Ad hoc: `tmux pipe-pane -t SESSION 'cat >> ~/.gpu-shell/SESSION.pane'` only when `tmux display -pt SESSION '#{pane_pipe}'` prints 0.

