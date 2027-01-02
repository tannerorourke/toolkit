# Processing and retries

## Capture states

Read `inbox`, `partial` and `review` by default. Include resolved items only for a named request, follow-up or reconciliation. Reopen an item with new input while retaining its ID and earlier outcomes.

| State | Use when |
| --- | --- |
| `inbox` | The thought still needs its first triage, even if capture already handled one request. |
| `review` | A user decision is needed, including an uncertain match or an ambiguous date. |
| `partial` | A known action is pending, blocked or unverified and no user decision takes precedence. |
| `processed` | Every request has a verified destination or an explicit disposition. Record a reason if nothing further is needed. |
| `archived` | A processed record has been filed according to the workspace's archive convention. |

Keep a record in place with `processed` when no archive convention exists. Ensure links survive any authorized move. Never delete originals as part of triage. A processed capture can point to a task that remains open for months.

## Outcome states

Keep one entry per distinct request. Record the kind, desired effect, state, and a stable destination ID or link when available. Include a trigger, dependency, reason or verification timestamp when useful.

- `pending` means a request is recorded and still needs action.
- `unverified` means a write may have succeeded. Check its destination before any retry.
- `linked` indicates an existing matching record. Include its actual status if it matters.
- `created` or `updated` means the destination confirmed the change.
- `scheduled` requires confirmation of the requested notification or event and its trigger.
- `resolved` records a specific disposition, such as a reference kept for history or a request withdrawn by the user.

Never mark task work complete merely because the task was created. Never report a notification on the strength of a Markdown checkbox, calendar draft or local pending request.

## Safe retries

1. In preview, stop at proposed changes. For writes, re-read the relevant source and destination. Respect intervening edits. If the user changed the intent, reconcile the new statement first.
2. Match by saved destination ID, capture ID or source anchor, then check equivalent open items by owner, action, project and trigger. Link an exact match. Surface ambiguous matches. Reuse the same underlying object for a reschedule.
3. Save a pending request before attempting a new effect. Use a stable request key derived from the capture and outcome when supported. Include a backlink only where its audience may see the source.
4. Verify the result and immediately persist the reference. If the write times out, record `unverified`. If the reference itself cannot be saved, report the returned ID and the failed local update. A rerun must check the destination even if the local entry still says `pending`. When verification is impossible, leave it unresolved.
5. Keep previous verified outcomes untouched on subsequent passes. Avoid extra log lines, rewrites or moves when nothing changed. Report a persistent blocker without creating another request.
