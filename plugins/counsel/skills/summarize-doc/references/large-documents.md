# Large document strategy

The default workflow assumes the document fits a reasonable token budget. For textbooks, multi-volume reports, longitudinal records, or survey papers with large appendices, reading everything is the wrong move. It blows the budget and usually produces a worse summary, because signal gets diluted by chrome.

**Trigger:** more than 50 pages, OR estimated input above 50k tokens, OR the document looks like a textbook, multi-chapter book, or longitudinal record.

## Three strategies, picked by request shape

| Strategy | When | What you read |
| --- | --- | --- |
| `full_read` | Document is small, or the user explicitly asks for comprehensive coverage ("summarize the whole book") | Everything except boilerplate |
| `selective` | Default for large documents. User asks about specific parts ("summarize chapter 4", "what does it say about transformers") | TOC, headers, the targeted pages, plus a page on either side for context |
| `recon_only` | User asks "what is this document?" or "what's in here?" | TOC, abstract or intro, conclusion, headers. No body text. |

## The recon pass

Always run recon before deciding what to read. It costs roughly 1 to 3 percent of the document and prevents expensive mistakes downstream.

Recon collects:

1. **Inventory.** Page count, file size, whether text is extractable or the file is image-based.
2. **Structure.** TOC if present, otherwise section headers harvested from page 1 and a sampling of every Nth page.
3. **Anchors.** First page (title and abstract), last one or two pages (conclusion or index), and any preface or executive summary.

Then decide which pages actually answer the user's question, read those, and skip the rest. Record both the read set and the reason in the output.

## Worked examples

**600-page textbook, user asks about chapter 7.** Do not read pages 1 to 600. Read the TOC (2 pages or fewer), the chapter 7 opening, the full body of chapter 7, and its summary if present. Report `pages_read: [3, 4, 187, 188, ..., 215]`, `pages_total: 612`, `strategy: "selective"`.

**80-page survey, user asks for a TL;DR.** Do not read all 80. Read the abstract, intro, conclusion, and the section header list to capture coverage breadth. Note in `extraction_summary.notes`: "Survey body skipped; coverage inferred from section structure."

**Longitudinal record, "summarize the last 6 months".** Do not read every note. Filter by date range first, then read the filtered set. If the format does not support filtering during read, use recon to find the date boundaries, then read that page range.

## Escalation triggers

Switch back toward fuller reading when:

- Recon reveals the document is shorter than expected.
- Targeted reading turns up "see Chapter X for full treatment" pointers the user will need.
- A follow-up question cannot be answered from the selective read. At that point read what is missing and update the summary rather than re-reading from scratch.

## Reporting

The summary must state what was and was not read. The user should never be surprised that only 30 pages of their 300-page document were read, and equally should never be surprised that all 300 were. Use `extraction_summary.strategy`, `pages_read`, and `pages_total`. For non-paginated formats (txt, html, long markdown), use character or line ranges and rename the fields accordingly (`chars_read`, `chars_total`).
