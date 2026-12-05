#!/usr/bin/env bash
# Watch a tmux session (or a log file) on the node and print one line per event
# for the Monitor tool: outcome lines, failure signatures, progress markers,
# an hourly heartbeat, and the end of the job however it ends.
#   node_watch.sh ALIAS SESSION|REMOTE_LOG [INTERVAL_S=120] [EXTRA_REGEX] [END_REGEX]
# Env: HEARTBEAT_MIN  minutes between '[watch] alive' lines, default 60, 0 disables
#      EXPECT_MIN     emit once when the job runs past this many minutes (optional)
#
# Session mode (no '/' in the target) reads ~/.gpu-shell/SESSION.pane, the pane
# transcript node_cmd.sh pipes, and ends on '[node_cmd] SESSION exit N' (or END_REGEX).
# It re-opens the transcript pipe if something closed it, and it checks whether
# the pane's shell still has a child: a job that ends
# without any terminal line is reported as '[watch] SESSION idle' and ends the
# watch with exit 1. Silence therefore never means 'still running'.
# Log mode (a path) reads that file and ends on the first 'OK '/'FAIL ' line.
set -uo pipefail
ALIAS=${1:?alias}; TARGET=${2:?tmux session or remote log path}; EVERY=${3:-120}; EXTRA=${4:-}
HEARTBEAT_MIN=${HEARTBEAT_MIN:-60}; EXPECT_MIN=${EXPECT_MIN:-0}
if [[ $TARGET == */* ]]; then
    MODE=log; FILE=$TARGET; END=${5:-'^(OK|FAIL) '}; PROBE="echo -1; echo on"
else
    MODE=session; FILE="~/.gpu-shell/$TARGET.pane"; END=${5:-"^\\[node_cmd\\] $TARGET exit "}
    PROBE="pgrep -P \$(tmux display -pt $TARGET '#{pane_pid}' 2>/dev/null) 2>/dev/null | wc -l
      if [ \"\$(tmux display -pt $TARGET '#{pane_pipe}' 2>/dev/null)\" = 0 ]; then tmux pipe-pane -t $TARGET 'cat >> $FILE' && echo reopened; else echo on; fi"
fi
PAT='^(OK|FAIL|SKIP) |Traceback|Killed|CUDA out of memory|MemoryError|OutOfMemory|No space left|exit [0-9]+$'
[[ -n $EXTRA ]] && PAT="$PAT|$EXTRA"
SSH=(ssh -o BatchMode=yes -o ConnectTimeout=15 -o ClearAllForwardings=yes "$ALIAS")
CLEAN="tr -d '\r' | sed 's/\x1b\[[0-9;?]*[A-Za-z]//g'"

seen=0; start=$(date +%s); beat=$start; beat_lines=0; warned=0; armed=0
while true; do
    if out=$("${SSH[@]}" "$PROBE; wc -l < $FILE 2>/dev/null; tail -n +$((seen + 1)) $FILE 2>/dev/null | $CLEAN" 2>/dev/null); then
        busy=$(sed -n 1p <<<"$out"); pipe=$(sed -n 2p <<<"$out"); total=$(sed -n 3p <<<"$out"); body=$(tail -n +4 <<<"$out")
        [[ $pipe == reopened ]] && echo "[watch] $TARGET transcript pipe was closed; reopened"
        if [[ $total =~ ^[0-9]+$ ]]; then
            if (( ! armed )); then
                # -- start at the current end of the transcript; the backlog belongs to earlier jobs
                echo "[watch] armed $ALIAS $TARGET: $total lines, busy=$busy"; armed=1; seen=$total
                if [[ $MODE == session && $busy == 0 ]]; then
                    last=$(tail -n 10 <<<"$body")
                    grep -qE "$END" <<<"$last" && { echo "[watch] $TARGET already finished:"; grep -E "$END" <<<"$last" | tail -n 1 | sed 's/^/    /'; exit 0; }
                    echo "[watch] $TARGET idle at arm time, no terminal line; last lines:"; tail -n 5 <<<"$last" | sed 's/^/    /'; exit 1
                fi
                sleep "$EVERY"; continue
            fi
            grep -E --line-buffered "$PAT" <<<"$body" | sed "s|^|[$(date +%H:%M)] |"
            seen=$total
            # -- the terminal line ends the watch
            grep -qE "$END" <<<"$body" && { echo "[watch] $TARGET finished"; exit 0; }
            # -- session mode: the shell has no child, so the job ended without a terminal line
            if [[ $MODE == session && $busy == 0 ]]; then
                echo "[watch] $TARGET idle: job ended with no terminal line; last lines:"
                tail -n 5 <<<"$body" | sed 's/^/    /'
                exit 1
            fi
        else
            echo "[watch] target not found yet: $FILE"
        fi
    else
        echo "[watch] ssh failed to $ALIAS"
    fi
    now=$(date +%s)
    if (( HEARTBEAT_MIN > 0 && now - beat >= HEARTBEAT_MIN * 60 )); then
        echo "[watch] alive $(date +%H:%M): $TARGET busy=$busy, +$((seen - beat_lines)) lines, $(( (now - start) / 60 )) min elapsed"
        beat=$now; beat_lines=$seen
    fi
    if (( EXPECT_MIN > 0 && ! warned && now - start >= EXPECT_MIN * 60 )); then
        echo "[watch] $TARGET past expected finish ($EXPECT_MIN min), still busy=$busy"; warned=1
    fi
    sleep "$EVERY"
done
