# Capture records

A capture preserves one thought and its context. An outcome is a separate object or disposition linked to it.

## Markdown

Use the [template](../templates/capture.md) as a shape. Replace every placeholder and omit empty optional sections. Use `Inbox/<id>.md` under the knowledge root unless the user chose another inbox. Generate `capture-YYYYMMDD-HHMMSS-<random>` from the local capture time and a fresh, collision-resistant suffix. Create exclusively, regenerating the suffix if occupied. Never overwrite an existing capture to resolve a collision.

| Field | Meaning |
| --- | --- |
| `id` | Stable identity across edits and moves. Reuse a service's native identity when available. |
| `created` | Original ISO 8601 timestamp with offset, quoted as a string. For imported notes with unknown dates use the string `unknown`. |
| `environment` | Resolved workspace label, such as `work` or `personal`. |
| `source` | Origin of the content, with a stable locator when available. |
| `status` | `inbox`, `partial`, `review`, `processed` or `archived`. |
| `timezone`, `projects`, `related` | Optional named timezone and lists of verified links. Quote YAML strings safely. |

Put the exact input in `Original`. Wrap the original in a tilde fence longer than any run of tildes in the input. Preserve headings and line breaks inside it. Keep added facts, assumptions and project links separate. For a later statement, append a timestamped entry under `Follow-ups`. Keep the original unless the user explicitly corrects it. Put outcome references and open requests under `Outcomes`.

## Plain notes and other sources

- Recognize a capture without frontmatter. Do not require the user to format notes or duplicate an existing record.
- For one writable inbox jot, retain the body and unrelated metadata. Add a stable ID and processing state on the first applied pass. Use a trustworthy original timestamp if available. A file edit date is insufficient for interpreting relative dates.
- For several items in a shared note, prefer existing block IDs. Otherwise retain a stable source locator and the exact excerpt, distinguishing repeated identical lines by occurrence. Match these before creating anything.
- For a read-only or mixed-purpose source, track outcomes on a linked capture in the writable inbox if authorized. Keep the source untouched. If the excerpt cannot be matched reliably after an edit, flag it for review.
- For service-backed captures, use native fields or linked metadata. Preserve the same distinctions even if the representation differs.
