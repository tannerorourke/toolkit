# task

Capture a thought without deciding where it belongs. Triage the inbox later, when you have enough context to distinguish an idea from an obligation.

| Action | Claude Code | Codex CLI |
| --- | --- | --- |
| Save a thought | `/task:capture Maybe add offline maps.` | `$task:capture Maybe add offline maps.` |
| Preview the inbox | `/task:triage preview` | `$task:triage preview` |
| Process the inbox | `/task:triage` | `$task:triage` |
| Narrow the scope | `/task:triage only Maps, up to 10 items` | `$task:triage only Maps, up to 10 items` |

## Install from a local Toolkit checkout

Run the commands for your host from the **parent** of the `toolkit` directory. If this checkout is already registered as `toolkit`, skip the marketplace command. If an existing `toolkit` entry points elsewhere, check that it includes this plugin before installing.

**Claude Code**

```bash
claude plugin marketplace add ./toolkit
claude plugin install task@toolkit
```

To try it for one session, run `claude --plugin-dir ./toolkit/plugins/task`.

**Codex CLI**

```bash
codex plugin marketplace add ./toolkit
codex plugin add task@toolkit
```

Start a new session after installation. The two skills share a plugin directory. Keep the references and template with them.

## Tell the agent where to save things

Put a short instruction in your private workspace instructions or provide it in the current conversation. For example, in a workspace with a `vault` directory, use the following.

> This is my personal workspace. My knowledge root is the vault folder in this workspace. Use vault/Inbox for captures and vault/Tasks.md for my task list. My timezone is America/Los_Angeles. I have no reminder integration here.

Use separate instructions and paths for work. Both hosts need access to the same inbox if you want to capture in one and triage in the other. Your data stays outside the plugin directory.

Without an inbox or knowledge root, capture returns an unsaved record. Without scheduling access, a reminder stays pending. This plugin has no background service. Only a connected service can deliver a notification.

## Try a round trip

1. Capture “Maybe build an offline map. Remind me next time I work on Maps.”
2. Preview triage. Expect a project idea and a separate reminder request. Preview leaves files untouched.
3. Apply triage. If the workspace lacks contextual reminders, the request stays pending. The idea remains an idea.
4. Run triage again. Expect no duplicate note, task or reminder.

The inbox also accepts plain Markdown from dictation or shortcuts. If you use `executor:make-task-reminder`, its ledger remains separate. Explicitly name it as a source to reconcile entries.

## Reference

- [Capture](skills/capture/SKILL.md) and [triage](skills/triage/SKILL.md)
- [Storage and permissions](references/capabilities.md), [capture format](references/capture-model.md), [routing](references/routing.md) and [retries](references/lifecycle.md)
- [Example template](templates/capture.md) and [future improvements](notes.md)
- [Claude Code plugins](https://code.claude.com/docs/en/plugins/install) and [OpenAI plugins](https://developers.openai.com/plugins/build/plugins)
