#!/usr/bin/env bash
# Launch a local long-running command detached, with the three properties an
# unattended job needs: a launcher-written exit line, a pid file for liveness,
# and a log the watch reads. Optional memory cap.
#   local_cmd.sh NAME 'COMMAND'
# Env: LOG   log path, default dump/logs/NAME.log under the cwd
#      MEM   MemoryMax for a systemd scope (e.g. 18G); unset runs uncapped
#      SWAP  MemorySwapMax for the scope, default 2G
# Writes ~/.run-wsl/NAME.pid and prints the log path. Refuses when NAME is
# still running (exit 4); FORCE=1 overrides.
set -euo pipefail
NAME=${1:?name}; CMD=${2:?command}
LOG=${LOG:-dump/logs/$NAME.log}; STATE=$HOME/.run-wsl; mkdir -p "$STATE" "$(dirname "$LOG")"
PIDF=$STATE/$NAME.pid
if [[ -f $PIDF ]] && kill -0 "$(cat "$PIDF")" 2>/dev/null && [[ ${FORCE:-0} != 1 ]]; then
    echo "FAIL $NAME is still running (pid $(cat "$PIDF")); wait, or FORCE=1" >&2; exit 4
fi
WRAP="{ $CMD; }; echo \"[local_cmd] $NAME exit \$?\""
if [[ -n ${MEM:-} ]]; then
    setsid nohup systemd-run --user --scope -q -p MemoryMax="$MEM" -p MemorySwapMax="${SWAP:-2G}" choom -n 1000 -- bash -c "$WRAP" >>"$LOG" 2>&1 </dev/null &
else
    setsid nohup bash -c "$WRAP" >>"$LOG" 2>&1 </dev/null &
fi
echo $! >"$PIDF"
echo "[local_cmd] $NAME launched pid $! at $(date '+%F %R') >> $LOG" | tee -a "$LOG"
