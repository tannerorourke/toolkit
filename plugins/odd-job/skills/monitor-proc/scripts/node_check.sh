#!/usr/bin/env bash
# One-line state of a job for the fail-safe wake: whether the local watch is
# alive, whether the node answers, whether the pane still runs something, and
# what it printed last. Deterministic; the caller acts on the fields.
#   node_check.sh ALIAS SESSION [END_REGEX]
# Prints: watch=alive|dead node=up|down pane=busy|idle|none pipe=on|reopened end=yes|no quiet=<min> last="<line>"
# 'pipe' is the transcript pipe-pane, re-opened here if something closed it; 'quiet' is
# minutes since the transcript last grew; 'last' comes from the live pane, not the file.
# END_REGEX defaults to the exit line node_cmd.sh appends; exit 0 always.
set -uo pipefail
ALIAS=${1:?alias}; SESSION=${2:?session}; END=${3:-"^\\[node_cmd\\] $SESSION exit "}
FILE="~/.gpu-shell/$SESSION.pane"

watch=dead; pgrep -f "node_watch.sh $ALIAS $SESSION( |$)" >/dev/null && watch=alive
out=$(ssh -o BatchMode=yes -o ConnectTimeout=15 -o ClearAllForwardings=yes "$ALIAS" "
    p=\$(tmux display -pt $SESSION '#{pane_pid}' 2>/dev/null)
    if [ -z \"\$p\" ]; then echo none; else pgrep -P \$p >/dev/null && echo busy || echo idle; fi
    if [ \"\$(tmux display -pt $SESSION '#{pane_pipe}' 2>/dev/null)\" = 0 ]; then tmux pipe-pane -t $SESSION 'cat >> $FILE' && echo reopened; else echo on; fi
    echo \$(( (\$(date +%s) - \$(stat -c %Y $FILE 2>/dev/null || date +%s)) / 60 ))
    tmux capture-pane -pt $SESSION -S -10 2>/dev/null | tr -d '\r' | grep -v '^[[:space:]]*$'" 2>/dev/null)
if [[ -z $out ]]; then
    echo "watch=$watch node=down pane=? pipe=? end=? quiet=? last=\"\""; exit 0
fi
pane=$(sed -n 1p <<<"$out"); pipe=$(sed -n 2p <<<"$out"); quiet=$(sed -n 3p <<<"$out"); tail_lines=$(tail -n +4 <<<"$out")
end=no; grep -qE "$END" <<<"$tail_lines" && end=yes
last=$(tail -n 1 <<<"$tail_lines" | cut -c1-160)
echo "watch=$watch node=up pane=$pane pipe=$pipe end=$end quiet=$quiet last=\"$last\""
