# Ideas for later versions

These are design notes. The two skills work without any of these changes.

## One inbox across devices

Let a phone shortcut write one Markdown file per thought, even offline. Preserve the original timestamp, timezone and a device-generated ID so a later sync can identify retries. Try this with plain files before adding a service. Test two offline captures with the same text and an edit made during triage.

## Connect the existing thought ledger

Executor already records a single thought and its delivery state. A future read-only importer could map its ID, original words, cue and external reference into a linked capture. Keep the ledger authoritative for completion. Test that an item scheduled by the phone arrives in triage without generating a second notification.

## Contextual reminders

Define a small set of observable triggers, starting with “next time I open this project.” A future workspace service could match the project, show the thought once, and record delivery or deferral. Keep a pending trigger visible when no service is listening.

## Add views only when the inbox needs them

- `task:today` could show commitments, upcoming reminders and appointments, with sources.
- `task:review` could surface unresolved requests, stale commitments and repeated ideas separately.
- `task:defer` could change a reminder trigger while preserving the underlying task's deadline.

## Check the cost of capture

Track how often a capture interrupts work for clarification, how many items need a correction after triage, and whether a second pass changes anything unexpectedly. Add configuration or automation only where those checks reveal a recurring problem.
