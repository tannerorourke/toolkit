# Chrome

Workflow steps for a subagent utilizing Claude in Chrome.

## Requirements

run `claude --chrome`, then check with `/chrome` to check. If this returns a positive result, check:

1. **Logged into claude.ai**: This skill does NOT handle login. If an agent hits a login screen, **this method cannot be used**. Never enter credentials, prompt the user for a password, or attempt SSO automation. Alert the user that they are not logged into claude.ai, and it has blocked this method of research. 
2. **Paid plan**: Requires Pro/Team/Max/Enterprise. If logged in and the Research toggle isn't visible, tell the user rather than substituting something else.

## Steps

The below steps outline how a Claude in Chrome agent should handle producing research. It does not document final output.

1. Open a new Chrome tab to `https://claude.ai` (*Note: If a login screen appears: STOP, do not proceed, report back to the main session that login is required.*)
2. Click "New chat" for a clean conversation. **Never** reuse an existing thread.
3. Sets the Research toggle "active", select the model and effort:
    - Finds the **Research** toggle (bottom left of the chat input) and clicks it on.
    - Finds the **model** toggle, ensure it is set to that decided in the previous step (Default: **Sonnet**)
    - Finds the **effort** toggle, ensure it is set to (Default: **High**).
    - Verify all three settings. If these settings cannot be found or verified, stop and report back. Do not send a query.
4. Types the query into the input and submits.
5. Polls every 30-60 seconds. Do not interrupt, refresh, or resend during this window. Completion looks like: no loading/progress indicator, a fully rendered report with citations.
6. Extracts the full response text and every citation/source link; never truncate or summarize-in-place at this step.
7. Generate the report.

## Guardrails

- **Research tool only.** If Research is unavailable for any reason (no paid plan, toggle missing, page error), do not fall back to typing the query into a regular claude.ai chat or searching using websites other than claude.ai and presenting it as research.
- **No credential handling.** Never type a password, click through SSO, or handle 2FA. Login is entirely the user's responsibility, done outside this skill.
- **One query per run.** Don't chain follow-up questions into the same Research session; each invocation is a single, complete query.
- **Patience.** 30+ minutes for complex queries is normal. Don't time out early or retry preemptively.
