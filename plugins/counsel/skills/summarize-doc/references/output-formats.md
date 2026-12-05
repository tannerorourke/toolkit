# Output formats

Three formats. JSON is the default; the other two are for when the user asks for bullets or prose.

## Default: structured JSON

Use this exact schema. Fields that do not apply to the document type stay present and set to `null` rather than being omitted, so downstream parsers never branch on key existence.

```json
{
  "document_metadata": {
    "title": "...",
    "source": "arxiv.org/abs/2401.12345 | filename.pdf | URL",
    "date": "2025-06-14",
    "authors": ["Last, F.", "..."],
    "venue": "NeurIPS 2024 | null",
    "doc_type": "research_paper | tech_report | clinical | blog | book_chapter",
    "total_pages": 12
  },
  "extraction_summary": {
    "mode": "shallow | standard | deep",
    "strategy": "full_read | selective | recon_only",
    "pages_read": [1, 2, 187, 188, 189, 215],
    "pages_total": 612,
    "size_estimate": "~18k input words to ~1.2k output words (est. compression ~7%)",
    "skipped_sections": ["references", "appendix_a", "acknowledgments"],
    "notes": null
  },
  "content": {
    "problem": "...",
    "contribution": "...",
    "method": "...",
    "results": "...",
    "limitations": "...",
    "datasets": ["MIMIC-IV", "..."],
    "compute": "...",
    "additional_fields": {}
  },
  "key_entities": {
    "methods": ["JEPA", "SAE", "..."],
    "datasets": ["..."],
    "models": ["..."],
    "benchmarks": ["..."],
    "people_orgs": ["..."]
  },
  "tags": {
    "topic": ["mechanistic_interpretability", "..."],
    "methodology": ["empirical_study", "..."],
    "relevance": "high | medium | low",
    "confidence": 0.85
  },
  "quotes_of_record": [
    {"text": "...", "page": 4, "why_kept": "definitional / numeric / scoping claim"}
  ]
}
```

`content.additional_fields` holds the type-specific fields from the playbook (`medications` for clinical, `thesis` for essays). Keep it nested rather than flattening, so the top-level schema stays stable across document types.

`size_estimate` is a labeled estimate, never a measurement. See the size reporting section in `SKILL.md`.

## Bullet-point summary

Used when the user asks for bullets or sends a casual "TL;DR this":

```markdown
**[Title]**, [Authors, Year]

**Problem.** One sentence.
**Approach.** One or two sentences.
**Headline results.** Numbers, with the baseline compared against.
**Limitations.** The most important one or two.
**Why it matters / who cites this for what.** One sentence.

*Tags:* topic1, topic2 - methodology - relevance: high
*Read: N of M pages. Est. compression ~X%.*
```

## Narrative synthesis

Used when the user asks for prose, a write-up, or a paragraph. One paragraph per major section, no headers, weaving method into results into limitations. Cite numbers inline. Close with one short paragraph on positioning ("this sits alongside X and Y; differs by Z"). Trail with the same italic read-and-compression line.

## Tag taxonomy

Tags are structured fields, not free-form labels. Pick from these categories:

- **`topic`** (1 to 3 values, snake_case): the research area. Prefer tags already used in the knowledge base if one is in context. Examples for ML and AI papers: `mechanistic_interpretability`, `representation_learning`, `language_models`, `rl`, `vision`, `multimodal`, `optimization`, `generative_models`, `evaluation`, `safety`, `alignment`, `agents`, `clinical_nlp`, `time_series`, `causal_inference`.
- **`methodology`** (1 to 2 values): `empirical_study`, `theoretical`, `position_paper`, `survey`, `benchmark`, `system_description`, `case_study`, `replication`, `dataset_release`.
- **`relevance`** (single value): `high`, `medium`, `low`. Reflects relevance to the user's stated interests where known, otherwise citation-worthiness in the field.
- **`confidence`** (float 0 to 1): confidence that the extraction faithfully represents the document. Drops when the document was image-heavy and needed OCR, when the domain terminology was unfamiliar, or when sections were missing or unreadable.

If you introduce a topic tag not in the list, record it in `extraction_summary.notes` as `"new_tag_introduced: <tag_name>"`. This keeps taxonomy drift visible.

When output is destined for a knowledge base with its own tag vocabulary (`references/profile.md` names any), that vocabulary replaces this taxonomy.
