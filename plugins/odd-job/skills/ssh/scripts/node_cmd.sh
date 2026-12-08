#!/usr/bin/env bash
# Run a command inside a named tmux session on the node, creating the session
# with the sidecar env, working directory and venv loaded when it does not exist.
#   node_cmd.sh ALIAS SESSION 'COMMAND'
# Env: REPO   directory under ~ to cd into on session start (optional)
#      VENV   venv activate path relative to REPO, default .venv/bin/activate
#      FORCE  1 sends even when the session's shell still has a running child
#
# Everything the pane shows is piped to ~/.gpu-shell/SESSION.pane on the node
# (tmux pipe-pane, opened only when '#{pane_pipe}' is 0: the -o flag toggles an
# existing pipe closed), and the command is followed by an unconditional
# '[node_cmd] SESSION exit N' line, so node_watch.sh has a terminal marker that
# does not depend on what the command prints or where its output was teed.
set -euo pipefail
ALIAS=${1:?alias}; SESSION=${2:?session}; CMD=${3:?command}
REPO=${REPO:-}; VENV=${VENV:-.venv/bin/activate}
SSH=(ssh -o BatchMode=yes -o ClearAllForwardings=yes "$ALIAS")

INIT='[ -f ~/.sidecar_env ] && . ~/.sidecar_env'
[[ -n $REPO ]] && INIT="$INIT; cd ~/$REPO && { [ -f $VENV ] && . $VENV; }"
INIT="$INIT; mkdir -p logs; set -o pipefail"

"${SSH[@]}" "tmux has-session -t $SESSION 2>/dev/null || {
    tmux new-session -d -s $SESSION
    tmux send-keys -t $SESSION '$INIT' Enter
}
mkdir -p ~/.gpu-shell
[ \"\$(tmux display -pt $SESSION '#{pane_pipe}')\" = 1 ] || tmux pipe-pane -t $SESSION 'cat >> ~/.gpu-shell/$SESSION.pane'"

# -- refuse to type into a pane whose shell is still running something
BUSY=$("${SSH[@]}" "pgrep -aP \$(tmux display -pt $SESSION '#{pane_pid}') || true")
if [[ -n $BUSY && ${FORCE:-0} != 1 ]]; then
    echo "FAIL $ALIAS:$SESSION is busy; wait for it or FORCE=1 to type over it:" >&2
    echo "$BUSY" >&2
    exit 4
fi

# -- send as a literal so quotes inside the command survive; the exit line is the watch's terminal marker
"${SSH[@]}" "tmux send-keys -t $SESSION -l \"\$(cat)\"; tmux send-keys -t $SESSION Enter" \
    <<<"{ $CMD; }; echo \"[node_cmd] $SESSION exit \$?\""
echo "sent to $ALIAS:$SESSION >> $CMD"
