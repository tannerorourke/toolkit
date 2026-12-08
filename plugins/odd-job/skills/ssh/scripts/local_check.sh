#!/usr/bin/env bash
# First-time local checks for driving a node through an ssh alias, run once per
# machine and again whenever access misbehaves. Reads only; prints one line per
# check and the public key line the cloud provider must be given.
#   local_check.sh ALIAS
set -uo pipefail
ALIAS=${1:?alias}; rc=0
ok()   { echo "OK   $*"; }
bad()  { echo "FAIL $*"; rc=1; }

m=$(stat -c %a ~/.ssh); [[ $m == 700 ]] && ok "~/.ssh mode $m" || bad "~/.ssh mode $m, want 700: chmod 700 ~/.ssh"
[[ -f ~/.ssh/config ]] || { bad "no ~/.ssh/config"; exit 1; }
m=$(stat -c %a ~/.ssh/config); [[ $m =~ ^6[04]{2}$ ]] && ok "config mode $m" || bad "config mode $m, want 600: chmod 600 ~/.ssh/config"

cfg() { ssh -G "$ALIAS" 2>/dev/null | awk -v k="$1" '$1==k{print $2; exit}'; }
HOST=$(cfg hostname); USER_=$(cfg user); KEY=$(cfg identityfile); KEY=${KEY/#\~/$HOME}
[[ $HOST != "$ALIAS" ]] && ok "Host $ALIAS -> $USER_@$HOST" || { bad "no Host $ALIAS block; add one with HostName, User, IdentityFile, ForwardAgent yes, ServerAliveInterval 30"; exit 1; }
grep -qE "^\s*IdentityFile" <(awk -v a="$ALIAS" '/^Host /{p=($2==a)} p' ~/.ssh/config) && ok "block names its IdentityFile" || bad "block has no IdentityFile line, so ssh will offer every key"

[[ -f $KEY ]] && ok "key $KEY" || { bad "key $KEY missing: ssh-keygen -t ed25519 -f $KEY"; exit 1; }
m=$(stat -c %a "$KEY"); [[ $m == 600 ]] && ok "key mode $m" || bad "key mode $m, want 600: chmod 600 $KEY"
[[ -f $KEY.pub ]] && ok "public half present" || bad "no $KEY.pub: ssh-keygen -y -f $KEY > $KEY.pub"

if ! ssh-keygen -y -P "" -f "$KEY" >/dev/null 2>&1; then
    ok "key is passphrase-protected, so it must live in the agent"
    base=$(basename "$KEY")
    # -- a node key enters the agent by hand, once per boot, when a node session needs it; no login script loads it
    FP=$(ssh-keygen -lf "$KEY.pub" | awk '{print $2}')
    ssh-add -l 2>/dev/null | grep -q "$FP" && ok "agent holds $base" \
        || bad "agent lacks $base; in a real terminal (not the '!' prefix) run: ssh-add $KEY"
else
    ok "key has no passphrase; batch ssh can use it directly"
fi

ENV=~/.config/gpu-shell/$ALIAS.env
if [[ -f $ENV ]]; then
    m=$(stat -c %a "$ENV"); [[ $m == 600 ]] && ok "env file $ENV" || bad "env file mode $m, want 600: chmod 600 $ENV"
else
    echo "NOTE no $ENV; push_env.sh has nothing to push (fine when the job needs no environment)"
fi

echo "public line to register with the provider (Lambda: SSH Keys page, then pick it at launch):"
cat "$KEY.pub"
exit $rc
