---
name: summarize-doc
description: Token-efficient structured extraction from a document for downstream use, using a recon-first selective-read strategy with configurable depth and tagged, parseable output. Use whenever a request needs structured extraction from a document, always for large documents (10+ pages) such as research papers, technical reports, blog posts, essays, and textbooks. Trigger on "summarize this", "TL;DR", "extract the methods/results/limitations", "what's the key finding", "ingest this into my knowledge base", or a document attached with a question about its content. Do NOT use for prose analysis of themes or interpretation with no structural extraction goal, for short documents, or for source code; answer those directly.
---

# Document Summarizer

Recon first, read selectively, extract into a fixed schema. Every output states what was read, what was skipped, and how confident the extraction is.

## Critical

- **Recon before reading.** Never read a large document front to back to find out what is in it.
- **State what you skipped.** Every output carries the read set and the skip list. Silent truncation reads as full coverage.
- **Never fabricate a measurement.** Size and compression figures are labeled estimates. See Size reporting.
- Clinical documents have their own rules. Read the Clinical section before touching one.
- Read `references/profile.md`: it names this user's synced destinations, credentialed-data rules and knowledge-base conventions. When `~/.claude/toolkit/profiles/summarize-doc.md` exists, read it in place of that file.

## Workflow

Follow in order. The boilerplate-skip step is what makes the token budget work.

1. **Identify document type** from filename, structure, and first page. Type drives the extraction template. See `references/type-playbook.md`.
2. **Select mode** from the user's phrasing. Default to **standard** if ambiguous. State the chosen mode in the output.
3. **Parse, recon first for anything large.** Get an inventory before reading body text: page count, table of contents, section headers. If the document is over 50 pages or an estimated 50k input tokens, switch to selective reading per `references/large-documents.md`. Read only pages you can justify. Parsing paths by format:

   | Format | How |
   | --- | --- |
   | `.pdf` | `Read` with the `pages` parameter (max 20 pages per call). If it errors with a poppler or `pdftoppm` message, the renderer is missing: fall back to PyMuPDF text extraction (`import fitz`, `page.get_text()`), then `pdftotext`, then ask for pasted text. |
   | `.docx` | `python-docx` or `pandoc` if installed. Otherwise unzip and read `word/document.xml` with `zipfile`, stripping tags, or ask the user to export to PDF or paste the text. |
   | `.txt` / `.md` | `Read`. On large files use `offset` and `limit` rather than reading the whole thing. |

4. **Drop boilerplate** before extraction, per the skip list for the type in `references/type-playbook.md`. Typically 30 to 60 percent of a paper.
5. **Extract structured fields** per mode and type.
6. **Assign tags** from the taxonomy in `references/output-formats.md`. Tags are structured so downstream code can join on them.
7. **Format output**, default JSON. Schema and the two alternate formats are in `references/output-formats.md`.
8. **Append the size report** as the final block, always, even if the user did not ask.

## Extraction modes

Target compression ratios (output over input). Use them to size the extraction; they are not hard caps.

| Mode | Target ratio | Includes | Use when |
| --- | --- | --- | --- |
| **shallow** | 1 to 3% | Title, abstract, key findings, conclusion | Surveying many docs; "high-level takeaway"; literature scans |
| **standard** | 5 to 10% | Methods, results, discussion, limitations | Default; "summarize this paper" |
| **deep** | 15 to 25% | Standard plus design rationale, ablations, failure cases, equations of record, full limitations | "Ingest into knowledge base"; papers you will cite or build on |

Prefer paraphrase over quotation in every mode. Quote only when exact wording carries meaning paraphrase would lose: a precise problem statement, a benchmark number, a definitional sentence. Keep quotes under 15 words.

## Size reporting

Report what was read and roughly how much it compressed. Do not report precision you do not have.

- Give page or section counts read against the total. These are known exactly.
- Give compression as a labeled estimate from word counts, for example "~18k input words to ~1.2k output, est. ~7%".
- Do **not** report wall-clock time or dollar cost. Neither is measurable from inside the session, and a fabricated number in a schema whose other fields are load-bearing is worse than an absent one.
- If the user needs exact token accounting, say that it requires counting outside the session and offer to write the extracted text to a file they can run a counter against.

## Clinical documents

When the document is or appears to be a clinical note, EHR export, or similar:

- Default to local-only processing. Do not send content to external services beyond the user's stated workflow.
- Do not include patient names, MRNs, dates of birth, addresses, or phone numbers in output unless the user has stated the data is de-identified or synthetic. When in doubt, use placeholders (`[NAME]`, `[MRN]`, `[DOB]`).
- For MIMIC-IV and similar research datasets, de-identification is established, so extraction can proceed normally.
- **Destination rule, which overrides the above.** If the source is credentialed research data (MIMIC-IV under the PhysioNet Credentialed Health Data Use Agreement) and any output will be written to a synced folder, a repository, or anywhere that leaves the machine, the agreement is stricter than de-identification. The rule and its list of what counts as row-level live in the project instruction file named in `references/profile.md`; aggregate statistics only.
- `tags.relevance` for clinical documents reflects clinical relevance (acuity, novelty of presentation), not research interest.

## Example invocations

**Shallow, paper survey.** *"I'm scanning interpretability papers. Quick TL;DR on this one."* with a PDF attached. Mode shallow, format bullets, type research_paper. Roughly a 200-token bullet block with tags.

**Deep, knowledge base ingestion.** *"Ingest this into my notes. I want to cite the method later."* Mode deep, format JSON, type research_paper. Full schema with ablation summary and quotes_of_record.

**Clinical, research dataset.** *"Summarize this MIMIC-IV discharge summary."* Mode standard, format JSON, type clinical. No name redaction needed. If the result is headed for a synced folder, aggregate only.

**Blog post, prose request.** *"Write me up a paragraph on this essay."* Mode standard, format narrative, type blog.

## Failure modes to watch for

- **Over-quoting.** More than roughly 15 percent verbatim means paraphrase harder. Summarization is compression *and* reframing.
- **Over-reading.** Reading the whole document when the user asked about a slice. A request for chapter 4 does not authorize chapters 1 to 3 and 5 to 20. Recon first, drill second.
- **Schema drift.** Do not omit JSON fields, set them to `null`. Downstream code breaks on missing keys.
- **Section misidentification.** Some papers bury "Limitations" inside "Discussion" or at the very end. Search structurally, not by header name.
- **Skipping too much in shallow mode.** A shallow summary that omits the headline result has failed. Headline numbers survive every mode.
- **Confidence inflation.** If the document was OCR'd from a scan, the abstract was unreadable, or the domain was unfamiliar, drop `tags.confidence` below 0.7 and say why in `extraction_summary.notes`.

## References

- `references/type-playbook.md` - per-type required fields and the boilerplate skip list. Open at step 1.
- `references/large-documents.md` - recon pass, the three read strategies, escalation triggers. Open at step 3 for anything over 50 pages.
- `references/output-formats.md` - JSON schema, bullet and narrative formats, tag taxonomy. Open at steps 6 and 7.
