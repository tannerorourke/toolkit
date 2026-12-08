# Hosts without the research-agent

Open this file when `counsel:research-agent` is missing or the host runs no subagents. Claude Code and Cowork run the agents and the plugin hook; claude.ai chat and Claude Desktop chat run neither, so the tiers, the confirmation and the hook's caps do not apply there. The method itself lives in `${CLAUDE_SKILL_DIR}/../../agents/research-agent.md`.

Take the first row that fits:

| Host offers | Do this |
| --- | --- |
| A native Research tool you can call, such as claude.ai's or Cowork's | Call it with the request's objective and scope as one query. Say once, in passing, that the host's own Research is running. |
| Subagents, but no `counsel:research-agent` | Dispatch a general subagent with the full text of the agent file followed by the brief. |
| Web search and fetch, no subagents (claude.ai or Desktop chat with Research off) | Follow the agent file yourself in this session, at tier 1 or 2 whatever the request asked. Say once, in passing, that the research runs here in the chat. Mention that turning on Research gives a deeper run only when the user asked for depth. |
| Web search only | Run plain searches, and say in the answer that it ran without the research method, so source depth and citation rigor are lower. |

The Chrome method in `chrome.md` drives claude.ai's Research toggle from Claude Code; open it only when the user asks for that.

Use one method for the whole task. Never mix hosts within one research run.
