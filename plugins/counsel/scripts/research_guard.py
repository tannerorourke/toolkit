"""PreToolUse hook holding the research agents to their briefs.

On dispatch, a tier 3 or 4 research brief with no user answer on its 'Confirmed:' line is denied.
Inside either research agent, writes stay in the research profile's report folder, reads stay there
or in the session's tool-results folder, and the research-agent's searches plus fetches stop at
its brief's tier cap, read from the profile's 'Call caps' line. Wired in hooks/hooks.json; reads the event on stdin.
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
CEILING = {1: 10, 2: 40, 3: 15, 4: 15}
DEFAULT_CEILING = 40
TTL = 86400
STATE = Path(tempfile.gettempdir()) / f"counsel-research-guard-{os.getuid()}.json"
DEFAULT_PROFILE = Path(__file__).resolve().parents[1] / "skills" / "research" / "references" / "profile.md"
REPORT_FOLDER = re.compile(r"\*\*Report folder:\*\*\s*`([^`]+)`")
CALL_CAPS = re.compile(r"^- \*\*Call caps:\*\*(.*)$", re.M)
TIER_CAP = re.compile(r"tier (\d) `(\d+)`")
TIER = re.compile(r"^Tier:\s*(\d)", re.M)
CONFIRMED = re.compile(r"^Confirmed:[ \t]*(.*)$", re.M)
UNCONFIRMED = {"", "not required"}


def profile() -> str:
    personal = Path.home() / ".claude" / "toolkit" / "profiles" / "research.md"
    return (personal if personal.exists() else DEFAULT_PROFILE).read_text()


def report_folder() -> Path:
    return Path(REPORT_FOLDER.search(profile())[1]).expanduser().resolve()


def caps() -> dict[int, int]:
    line = CALL_CAPS.search(profile())
    return CEILING | ({int(t): int(n) for t, n in TIER_CAP.findall(line[1])} if line else {})


# -- parallel agents hit this file at once, so every read-modify-write holds the lock;
#    counts older than TTL drop on each pass
@contextmanager
def call_counts():
    with open(STATE.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = json.loads(STATE.read_text()) if STATE.exists() else {}
        now = time.time()
        data = {k: v for k, v in data.items() if now - v[-1] < TTL}
        yield data
        STATE.write_text(json.dumps(data))


def session_dir(event: dict) -> Path:
    transcript = Path(event["transcript_path"])
    return next((p for p in transcript.parents if p.name == event["session_id"]), transcript.with_suffix(""))


# -- the agent's own transcript opens with its brief, the one place the agent id meets the tier
def ceiling(event: dict) -> int:
    transcript = session_dir(event) / "subagents" / f"agent-{event['agent_id']}.jsonl"
    try:
        content = json.loads(transcript.open().readline())["message"]["content"]
    except (OSError, ValueError, KeyError):
        return DEFAULT_CEILING
    text = content if isinstance(content, str) else " ".join(c.get("text", "") for c in content)
    return caps().get(int(m[1]), DEFAULT_CEILING) if (m := TIER.search(text)) else DEFAULT_CEILING


def dispatch(tool_input: dict) -> str | None:
    tier, answer = TIER.search(prompt := tool_input.get("prompt", "")), CONFIRMED.search(prompt)
    if (tool_input.get("subagent_type") == RESEARCHER and tier and int(tier[1]) >= 3
            and (not answer or answer[1].strip().lower() in UNCONFIRMED)):
        return ("a tier 3 or 4 research brief needs the user's answer on its 'Confirmed:' line;"
                " ask the user before dispatching")
    return None


# -- the agents read untrusted web text and hold an outbound fetch, so they write only reports and
#    read only reports and what the harness saved for them (fetched PDFs, long tool output)
def inside(event: dict) -> str | None:
    agent, tool = event.get("agent_type"), event.get("tool_name")
    if agent not in AGENTS:
        return None
    if tool in ("WebSearch", "WebFetch"):
        if agent != RESEARCHER:
            return None
        with call_counts() as calls:
            n, cap = calls.get(event["agent_id"], [0, None])[:2]
            cap = cap or ceiling(event)
            if n >= cap:
                return f"{agent} has used its {cap} searches and fetches for its tier; write what you have"
            calls[event["agent_id"]] = [n + 1, cap, time.time()]
        return None
    path = Path(event.get("tool_input", {}).get("file_path", "")).expanduser().resolve()
    roots = [report_folder()] + ([session_dir(event) / "tool-results"] if tool == "Read" else [])
    if any(path.is_relative_to(r) for r in roots):
        return None
    return (f"{agent} writes only under the report folder {roots[0]} and reads there"
            f" or in its tool results, never {path}")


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
