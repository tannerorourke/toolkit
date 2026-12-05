#!/usr/bin/env bash
# Push a local per-alias env file to the node over a pipe and make every shell
# there see it: the file lands as ~/.sidecar_env (mode 600) and one source line
# is inserted at the top of ~/.bashrc, above Ubuntu's interactive guard, so
# batch ssh commands, tmux sessions and logins all inherit the exports.
# Prints variable names only; no value ever reaches stdout.
#   push_env.sh ALIAS [FILE]      FILE defaults to ~/.config/gpu-shell/ALIAS.env
set -euo pipefail
ALIAS=${1:?alias}; FILE=${2:-$HOME/.config/gpu-shell/$ALIAS.env}
[[ -f $FILE ]] || { echo "no env file at $FILE; write export lines there (chmod 600) or pass a path" >&2; exit 1; }
m=$(stat -c %a "$FILE"); [[ $m == 600 ]] || { echo "$FILE mode $m, want 600: chmod 600 $FILE" >&2; exit 1; }
grep -qE '^export [A-Za-z_][A-Za-z0-9_]*=' "$FILE" || { echo "$FILE holds no 'export NAME=' lines" >&2; exit 1; }

SSH=(ssh -o BatchMode=yes -o ClearAllForwardings=yes "$ALIAS")
"${SSH[@]}" 'umask 077; cat > ~/.sidecar_env' < "$FILE"
"${SSH[@]}" 'L="[ -f ~/.sidecar_env ] && . ~/.sidecar_env"
    grep -qxF "$L" ~/.bashrc 2>/dev/null || { printf "%s\n" "$L" | cat - ~/.bashrc > ~/.bashrc.new && mv ~/.bashrc.new ~/.bashrc; }'
NAMES=$(grep -o '^export [A-Za-z_][A-Za-z0-9_]*' "$FILE" | sed 's/export //' | tr '\n' '|' | sed 's/|$//')
# -- a fresh connection is a fresh shell; what it prints is what jobs will see
SEEN=$("${SSH[@]}" "printenv | grep -oE '^($NAMES)=' | cut -d= -f1 | tr '\n' ' '")
echo "pushed: ${NAMES//|/ }"
echo "fresh batch shell sees: ${SEEN:-none}"
[[ -n $SEEN ]] && echo "OK   env live on $ALIAS" || { echo "FAIL exports not visible to batch ssh; node_cmd.sh still sources ~/.sidecar_env" >&2; exit 2; }
