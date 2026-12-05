# Hosts without the research-agent

Open this file when `counsel:research-agent` is missing or the host has no subagents. The method itself lives in `${CLAUDE_SKILL_DIR}/../../agents/research-agent.md`; read that file and follow its steps.

Choose the first row that fits:

| Host offers | Do this |
| --- | --- |
| A native Research mode, such as Cowork's | Enable it, send the brief's Objective and Scope as one query, and ask for the report structure in the agent file. State in the report's Method line that it ran natively. |
| Subagents, but no `counsel:research-agent` | Dispatch a general subagent with the full text of the agent file followed by the brief. |
| No subagents, with web search and fetch | Follow the agent file yourself in this session, at tier 1 or 2 only. |
| claude.ai's Research toggle, and the user asks for it | Follow `chrome.md`. |
| Web search only | Run plain searches, and state in the answer that it ran without the research method, so source depth and citation rigor are lower. |

Use one method for the whole task. Never mix hosts within one research run.
