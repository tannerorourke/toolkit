#!/usr/bin/env bash
# One-line state of a local job for the fail-safe wake: whether the watch is
# alive, whether the process still runs, whether the terminal line landed, and
# what the log printed last. Deterministic; the caller acts on the fields.
#   local_job_check.sh NAME [END_REGEX]
# Prints: watch=alive|dead proc=busy|idle end=yes|no quiet=<min> last="<line>"
set -uo pipefail
NAME=${1:?name}; END=${2:-"^\\[local_cmd\\] $NAME exit "}
LOG=${LOG:-dump/logs/$NAME.log}; PIDF=$HOME/.run-wsl/$NAME.pid
watch=dead; pgrep -f "local_watch.sh $NAME( |$)" >/dev/null && watch=alive
proc=idle; [[ -f $PIDF ]] && kill -0 "$(cat "$PIDF")" 2>/dev/null && proc=busy
end=no; last=""; quiet=-1
if [[ -f $LOG ]]; then
    tail -n 20 "$LOG" | grep -qE "$END" && end=yes
    last=$(tail -n 1 "$LOG" | tr -d '\r' | cut -c1-120)
    quiet=$(( ( $(date +%s) - $(stat -c %Y "$LOG") ) / 60 ))
fi
echo "watch=$watch proc=$proc end=$end quiet=$quiet last=\"$last\""
