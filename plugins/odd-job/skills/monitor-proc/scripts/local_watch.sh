#!/usr/bin/env bash
# Watch a local job launched by local_cmd.sh and print one line per event for the
# Monitor tool: outcome lines, failure signatures, progress markers, a heartbeat,
# and the end of the job however it ends. Liveness comes from the pid, never
# from the log, so a job that dies silently is reported, not waited on.
#   local_watch.sh NAME [INTERVAL_S=120] [EXTRA_REGEX] [END_REGEX]
# Env: LOG            log path, default dump/logs/NAME.log under the cwd
#      HEARTBEAT_MIN  minutes between '[watch] alive' lines, default 60, 0 disables
#      EXPECT_MIN     emit once when the job runs past this many minutes
set -uo pipefail
NAME=${1:?name}; EVERY=${2:-120}; EXTRA=${3:-}; END=${4:-"^\\[local_cmd\\] $NAME exit "}
LOG=${LOG:-dump/logs/$NAME.log}; PIDF=$HOME/.run-wsl/$NAME.pid
HEARTBEAT_MIN=${HEARTBEAT_MIN:-60}; EXPECT_MIN=${EXPECT_MIN:-0}
PAT='^(OK|FAIL|SKIP) |Traceback|Killed|CUDA out of memory|MemoryError|OutOfMemory|No space left|exit [0-9]+$'
[[ -n $EXTRA ]] && PAT="$PAT|$EXTRA"
alive() { [[ -f $PIDF ]] && kill -0 "$(cat "$PIDF")" 2>/dev/null; }

seen=0; start=$(date +%s); beat=$start; beat_lines=0; warned=0; armed=0
while true; do
    if [[ -f $LOG ]]; then
        total=$(wc -l <"$LOG"); busy=0; alive && busy=1
        if (( ! armed )); then
            echo "[watch] armed $NAME: $total lines, busy=$busy"; armed=1; seen=$total
            if (( busy == 0 )); then
                tail -n 10 "$LOG" | grep -qE "$END" && { echo "[watch] $NAME already finished:"; tail -n 10 "$LOG" | grep -E "$END" | tail -n 1 | sed 's/^/    /'; exit 0; }
                echo "[watch] $NAME idle at arm time, no terminal line; last lines:"; tail -n 5 "$LOG" | sed 's/^/    /'; exit 1
            fi
            sleep "$EVERY"; continue
        fi
        body=$(tail -n +$((seen + 1)) "$LOG" | tr -d '\r')
        grep -E "$PAT" <<<"$body" | sed "s|^|[$(date +%H:%M)] |"
        seen=$total
        grep -qE "$END" <<<"$body" && { echo "[watch] $NAME finished"; exit 0; }
        if (( busy == 0 )); then
            echo "[watch] $NAME idle: process gone with no terminal line; last lines:"; tail -n 5 "$LOG" | sed 's/^/    /'; exit 1
        fi
    else
        echo "[watch] log not found yet: $LOG"
    fi
    now=$(date +%s)
    if (( HEARTBEAT_MIN > 0 && now - beat >= HEARTBEAT_MIN * 60 )); then
        echo "[watch] alive $(date +%H:%M): $NAME busy=${busy:-?}, +$((seen - beat_lines)) lines, $(( (now - start) / 60 )) min elapsed"
        beat=$now; beat_lines=$seen
    fi
    if (( EXPECT_MIN > 0 && ! warned && now - start >= EXPECT_MIN * 60 )); then
        echo "[watch] $NAME past expected finish ($EXPECT_MIN min), still busy=${busy:-?}"; warned=1
    fi
    sleep "$EVERY"
done
