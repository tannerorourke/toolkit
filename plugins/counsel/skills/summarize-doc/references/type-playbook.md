# Document type playbook

What to prioritize varies sharply by type. Use the matching block as the extraction template, then drop everything in the skip list for that type.

## Research paper (arXiv / NeurIPS / ICML / workshop)

Required fields: **problem**, **contribution**, **method** (architecture + training + data), **results** (headline numbers plus the baselines compared), **limitations**, **datasets**, **compute**.

In deep mode also pull: ablation table summary, design choices with rationale, failure modes, related-work positioning (one sentence), reproducibility notes (code link, seeds).

Skip: full references and bibliography (keep a count, "47 references"), acknowledgments, author bios, full appendices in shallow and standard modes (in deep mode include ablation appendices only), reproducibility checklists, broader-impact statements unless the paper is about ethics or safety, figure source URLs, hyperparameter tables in shallow mode.

## Technical report / whitepaper

Required fields: **system goal**, **architecture**, **evaluation setup**, **headline metrics**, **trade-offs**, **deployment context**, **known issues**.

Reports lean on diagrams. When a figure carries information the text does not, describe it in one or two sentences rather than skipping it.

Skip: cover-page chrome, version history, table of contents, glossaries (keep the glossary terms as `key_entities` instead).

## Healthcare / clinical document

Privacy rules come first. See the clinical section in `SKILL.md` before doing anything else.

Required fields, when handling is appropriate: **document type** (discharge summary, progress note, consult), **diagnoses with ICD codes if present**, **procedures**, **medications** (drug, dose, route, frequency), **relevant labs and vitals**, **plan**, **disposition**.

Skip: demographic chrome, signature blocks, repeated headers and footers, standard order-set boilerplate, scanned form artifacts. Keep all medication, dosing, and diagnostic data verbatim.

## Blog post / essay

Required fields: **thesis or main claim**, **supporting arguments** in order, **evidence** (data, citations, anecdotes, labeled by type), **counterarguments addressed**, **conclusion or call to action**.

Personal essays are often loose-structured. Extract the arc, not the section headers.

Skip: author bio, newsletter signup calls to action, related-post links, comment sections, share widgets.

## Book / long-form

Work per chapter rather than whole-book unless explicitly asked otherwise. Per chapter: **chapter thesis**, **3 to 5 key concepts** each with a one-sentence definition, **memorable arguments or examples**, **how the chapter advances the book's overall argument**.

## Why the skip list matters

Dropping boilerplate is the single largest token saver, typically 30 to 60 percent of a paper, and it is the difference between a 5 percent and a 25 percent compression ratio. Record what was dropped in `extraction_summary.skipped_sections`. Transparency about what was cut is more useful than pretending nothing was.
