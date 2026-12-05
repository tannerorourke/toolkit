#!/usr/bin/env bash
# Verify this session can drive a node through an existing ssh alias. Reads the
# alias from ~/.ssh/config (never writes it), checks the agent holds the alias's
# key, re-pins the host key for the current IP, and tests a batch login.
#   node_access.sh ALIAS               check access, print node facts
#   node_access.sh --set-ip ALIAS IP   rewrite only the HostName line of that block
#   node_access.sh --teardown ALIAS    confirm the node is gone, drop its host key
# Exit codes: 1 alias or key missing, 2 node rejects the key, 3 key not in agent.
set -euo pipefail

if [[ ${1:-} == "--set-ip" ]]; then
    ALIAS=${2:?alias}; IP=${3:?ip}
    grep -qE "^Host[[:space:]]+$ALIAS([[:space:]]|$)" ~/.ssh/config || { echo "no Host $ALIAS block" >&2; exit 1; }
    awk -v a="$ALIAS" -v ip="$IP" '
        /^Host /{inblk=($2==a)}
        inblk && $1=="HostName"{sub($2, ip)}
        {print}' ~/.ssh/config > ~/.ssh/config.tmp && mv ~/.ssh/config.tmp ~/.ssh/config && chmod 600 ~/.ssh/config
    echo "OK   Host $ALIAS HostName -> $IP (nothing else touched)"
    exit 0
fi

if [[ ${1:-} == "--teardown" ]]; then
    ALIAS=${2:?alias}
    IP=$(ssh -G "$ALIAS" 2>/dev/null | awk '$1=="hostname"{print $2}')
    if ssh -o BatchMode=yes -o ConnectTimeout=5 -o ClearAllForwardings=yes "$ALIAS" true 2>/dev/null; then
        echo "STILL UP $ALIAS ($IP): terminate it in the console first" >&2; exit 1
    fi
    ssh-keygen -R "$IP" >/dev/null 2>&1 || true
    echo "OK   $ALIAS ($IP) unreachable, host key dropped; Host block left in place"
    exit 0
fi

ALIAS=${1:?alias}
cfg() { ssh -G "$ALIAS" 2>/dev/null | awk -v k="$1" '$1==k{print $2; exit}'; }
HOST=$(cfg hostname); USER_=$(cfg user); KEY=$(cfg identityfile); KEY=${KEY/#\~/$HOME}
[[ $HOST != "$ALIAS" ]] || { echo "no Host $ALIAS block in ~/.ssh/config" >&2; exit 1; }
[[ -f $KEY && -f $KEY.pub ]] || { echo "Host $ALIAS names IdentityFile $KEY, which is missing" >&2; exit 1; }

# -- a passphrase-protected key must already sit in the agent; batch ssh cannot prompt
FP=$(ssh-keygen -lf "$KEY.pub" | awk '{print $2}')
if ! ssh-add -l 2>/dev/null | grep -q "$FP"; then
    echo "key $KEY is not in the ssh agent. In a real terminal (not the '!' prefix, it has no tty) run:" >&2
    echo "    ssh-add $KEY" >&2
    exit 3
fi

# -- a reused IP with a new host key would otherwise refuse; re-pin every time
ssh-keygen -R "$HOST" >/dev/null 2>&1 || true
ssh-keyscan -T 10 -t ed25519 "$HOST" 2>/dev/null >> ~/.ssh/known_hosts \
    || { echo "keyscan failed for $HOST (node not up yet?)" >&2; exit 2; }

SSH=(ssh -o BatchMode=yes -o ConnectTimeout=10 -o ClearAllForwardings=yes "$ALIAS")
if ! "${SSH[@]}" true 2>/dev/null; then
    echo "FAIL $ALIAS ($USER_@$HOST) rejects $KEY. On the node, append this line to ~/.ssh/authorized_keys, then rerun:" >&2
    cat "$KEY.pub" >&2
    exit 2
fi
echo "OK   ssh $ALIAS ($USER_@$HOST) via $KEY"
"${SSH[@]}" '
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>/dev/null || echo "no GPU visible"
    printf "disk %s free of %s   cpu %s   ram %s GB\n" $(df -h / | awk "NR==2{print \$4, \$2}") $(nproc) $(free -g | awk "NR==2{print \$2}")
    tmux ls 2>/dev/null || echo "tmux: no sessions"
    ls'
