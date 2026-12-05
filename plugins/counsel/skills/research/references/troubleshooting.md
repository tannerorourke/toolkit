# Troubleshooting

Applies to the Claude in Chrome method, which runs only in Claude Code. A missing native Research toggle or `counsel:research-agent` is not an error: it is the signal to follow `hosts.md`.

## Chrome extension will not connect

Symptom: `claude --chrome` does not connect, or `/chrome` reports no connection.

Most common cause is Claude Desktop and Claude Code both being installed and conflicting over the native messaging host registration. The fix is platform-specific, and the host is registered differently per platform:

- **macOS.** Move the registration aside, then restart Chrome:

  ```bash
  mv ~/Library/Application\ Support/Google/Chrome/NativeMessagingHosts/com.anthropic.claude_browser_extension.json \
     ~/Library/Application\ Support/Google/Chrome/NativeMessagingHosts/com.anthropic.claude_browser_extension.json.backup
  ```

  Quit Chrome fully (Cmd+Q), reopen, click the extension icon, retry `claude --chrome`. Revert by reversing the `mv`.

- **Windows, including Chrome on Windows driven from WSL.** The native messaging host is registered in the Windows registry rather than as a file, so the command above does not apply and there is no WSL-side path to move. Quit Claude Desktop entirely, fully restart Chrome, and retry. If it still fails, ask the user to check the extension from the Chrome side; do not go editing the registry from here.

- **Linux.** Look under `~/.config/google-chrome/NativeMessagingHosts/` for the equivalent file and apply the macOS approach.

Note the environment before offering a fix. Running a macOS command path on WSL will always fail and wastes a cycle.

## Research toggle missing

Confirm the account is on a paid plan (Pro, Team, Max, or Enterprise). Confirm the browser is actual Google Chrome, not Brave, Arc, or another Chromium fork.

If the toggle is absent, this method is unavailable. Fall to the next tier in Step 1 rather than typing the query into a regular chat and presenting the result as research.

## Stuck at login

Do not retry automatically and never handle credentials. Report to the user that claude.ai login is required, and wait for them to log in manually before retrying.

## Run appears to hang

30+ minutes is normal for complex queries. Do not interrupt, refresh, resend, or preemptively retry. Completion looks like no loading or progress indicator plus a fully rendered report with citations. If the tab has genuinely errored (page error, disconnect), report the failure rather than resubmitting into the same thread.
