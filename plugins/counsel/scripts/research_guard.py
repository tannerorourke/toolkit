"""PreToolUse hook holding the research agents to their briefs.

On dispatch, a tier 3 or 4 research brief with no user answer on its 'Confirmed:' line is denied,
and the folders of the '.md' paths a research brief names are registered. Inside either research
agent, Read and Write stay in registered folders, and searches plus fetches stop at CALL_CEILING.
Wired in hooks/hooks.json; reads the event on stdin.
  python3 scripts/research_guard.py < event.json
"""
import fcntl
import json
import os
import re
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

RESEARCHER = "counsel:research-agent"
AGENTS = {RESEARCHER, "counsel:citation-checker"}
CALL_CEILING = 40
TTL = 86400
STATE = Path(tempfile.gettempdir()) / f"counsel-research-guard-{os.getuid()}.json"
MD_PATH = re.compile(r"~?/[^\s'\"`<>()]+\.md")
TIER = re.compile(r"^Tier:\s*(\d)", re.M)
CONFIRMED = re.compile(r"^Confirmed:[ \t]*(.*)$", re.M)
UNCONFIRMED = {"", "not required"}


# -- parallel agents hit this file at once, so every read-modify-write holds the lock;
#    entries older than TTL drop on each pass
@contextmanager
def state():
    with open(STATE.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = json.loads(STATE.read_text()) if STATE.exists() else {}
        now = time.time()
        data = {k: {key: v for key, v in data.get(k, {}).items() if now - v[-1] < TTL}
                for k in ("roots", "calls")}
        yield data
        STATE.write_text(json.dumps(data))


def dispatch(tool_input: dict) -> str | None:
    kind, prompt = tool_input.get("subagent_type"), tool_input.get("prompt", "")
    if kind not in AGENTS:
        return None
    tier, answer = TIER.search(prompt), CONFIRMED.search(prompt)
    if (kind == RESEARCHER and tier and int(tier[1]) >= 3
            and (not answer or answer[1].strip().lower() in UNCONFIRMED)):
        return ("a tier 3 or 4 research brief needs the user's answer on its 'Confirmed:' line;"
                " ask the user before dispatching")
    with state() as s:
        for p in MD_PATH.findall(prompt):
            s["roots"][str(Path(p).expanduser().resolve().parent)] = [time.time()]
    return None


# -- the agents read untrusted web text and hold an outbound fetch, so their file access
#    stays inside the folders their briefs named
def inside(event: dict) -> str | None:
    agent, tool = event.get("agent_type"), event.get("tool_name")
    if agent not in AGENTS:
        return None
    if tool in ("WebSearch", "WebFetch"):
        if agent != RESEARCHER:
            return None
        with state() as s:
            n = s["calls"].get(event["agent_id"], [0])[0]
            if n >= CALL_CEILING:
                return f"{agent} has used its {CALL_CEILING} searches and fetches; write what you have"
            s["calls"][event["agent_id"]] = [n + 1, time.time()]
        return None
    path = Path(event.get("tool_input", {}).get("file_path", "")).expanduser().resolve()
    with state() as s:
        roots = list(s["roots"])
    if any(path.is_relative_to(r) for r in roots):
        return None
    return f"{agent} reads and writes only in the folders its brief names, never {path}"


def ours(event: dict) -> bool:
    return (event.get("agent_type") in AGENTS
            or event.get("tool_input", {}).get("subagent_type") in AGENTS)


def main() -> None:
    event = json.load(sys.stdin)
    try:
        reason = dispatch(event.get("tool_input", {})) if event.get("tool_name") in ("Agent", "Task") \
            else inside(event)
    # -- fail closed for the research agents alone; every other call passes
    except Exception as e:
        reason = f"research_guard failed: {e!r}" if ours(event) else None
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}))


if __name__ == "__main__":
    main()
