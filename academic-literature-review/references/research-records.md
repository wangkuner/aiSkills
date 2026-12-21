# Research workspace and record formats

Use the following layout for substantial reviews. Records are UTF-8 JSON (arrays or objects as specified), except append-only JSON Lines search history and BibTeX. JSON field names below are stable, and examples use schema version 1. Additional fields are allowed. Use ISO 8601 dates, neutral stable IDs (`P0001` for paper candidates, `S0001` for search activities, `C0001` for synthesis claims, `E0001` within a paper). Use null for unavailable scalar values and empty arrays for legitimately empty lists. Document unavailable evidence rather than inventing values.

```text
review-folder/
  protocol.json
  search-history.jsonl
  papers.json
  screening.json
  pdfs/                       # downloaded papers only; local PDFs may remain external
  extractions/P0001.json
  evidence-matrix.json
  references.bib
  verification.json
  literature-review.docx
```

## Protocol

`protocol.json` is one object with these fields.

| Field | Format |
|---|---|
| schema_version | integer, 1 |
| mode | discovery, local, or hybrid |
| external_search_allowed | boolean, false for an exclusive corpus |
| question | string |
| scope | string describing topic boundaries, dates, population/system, review type, intended audience |
| inclusion_criteria, exclusion_criteria | arrays of strings |
| corpus_roots | array of directory paths, relative to workspace or absolute |
| citation_style | string |
| created_at, updated_at | ISO date/time strings |
| coverage_and_stopping | string, planned coverage/stopping criterion and later actual stopping condition or limits |
| document | workspace-relative DOCX filename |

Document changes to scope, restrictions or criteria in a `revisions` array with date and explanation. For a substantial review, keep a compact `coverage_by_theme` array: for each theme, record the question or method family, anchor and evidence paper IDs, follow-up search IDs when applicable, and any remaining gaps or access limitations. It may include excluded paper IDs as bibliographic leads, not as evidence. Older records need not be migrated solely to add this field. Set actual stopping condition before completing the review. Respect external-search restrictions throughout, including metadata, citation chasing, and gap checks.

## Search history

`search-history.jsonl` contains one independent object per executed activity, including local inventory. Append new activities on resume. Log failed and limited searches as well as successful ones.

| Field | Format |
|---|---|
| id | S-number, unique |
| date | ISO date/time |
| kind | keyword, backward, forward, targeted, metadata, or inventory |
| provider | actual database, repository, or corpus path/tool |
| query | exact query or identifier; inventory path and file pattern for local activities |
| filters | object, actual applied filters, empty if none |
| returned_count | integer or null when provider does not report |
| retrieved_count | integer, number of result items actually retrieved or inventoried |
| paper_ids | array of IDs of cataloged candidates from this activity, including known duplicates where applicable |
| notes | string for truncation, failures, screening at retrieval, seed publication, or other limitations |

Counts need not equal the number of IDs: multiple results may refer to one paper or an activity may retrieve records excluded from cataloging for recorded reasons. Do not overwrite prior searches. Exclusive local-only histories contain only inventory activities, including inventories of revised corpora. In local mode an explicitly permitted external metadata lookup may be logged as metadata; searching for additional literature requires hybrid mode.

## Bibliography and screening

`papers.json` is an array of candidate objects. Every candidate ID stays stable, even if excluded or merged. The verified sources used in the review must have complete bibliographic metadata to the extent obtainable.

| Field | Format |
|---|---|
| id | P-number |
| title | string |
| authors | array of strings in BibTeX name format, e.g. "Smith, Jane" |
| year | integer or null |
| venue | string or null |
| doi, url | string or null, verified when known |
| entry_type | article, inproceedings, book, incollection, phdthesis, mastersthesis, techreport, or misc |
| version, publication_status | strings indicating preprint/version and peer review, correction/retraction or uncertainty |
| metadata_status | verified, partial, or pending |
| verified_from | source URL or local PDF locator explaining verification, string or null |
| access | full_text, partial_text, remote_full_text, abstract_only, unavailable, or pending |
| pdf_path | workspace-relative or absolute path, string or null |
| sha256 | lowercase SHA-256 hex of the exact PDF bytes, or null |
| study_id | string or null, shared for works reporting a common study/dataset |

Optional fields volume, issue, pages, publisher, and notes are strings. For included candidates, verify identity and record any missing bibliographic details; only use verified metadata in BibTeX. No external metadata request in local-only mode. Complete a separate `screening.json` array of objects with `paper_id`, `stage` (title_abstract or full_text), `decision` (include, exclude, pending), `reason` (string), and `duplicate_of` (retained paper ID or null). There is one current decision per paper. Store historical decisions as optional `history` entries with date, stage, decision, and reason. Record pending work and exclusions explicitly. Included sources must have verified metadata or clearly identified partial metadata checked against a reliable source, and readable full or partial text or a documented abstract-only exception. Duplicates are excluded with a retained ID. If downloads remain technically blocked but the permitted complete PDF is viewable remotely, use remote_full_text with its PDF URL, null path/hash and notes explaining the retrieval limitation. No unavailable or pending source can be included.

## Paper extractions

Create `extractions/P-number.json` for each included paper after actual reading. Copy [extraction template](../assets/extraction-template.json) and replace example values. The machine-readable [JSON Schema](../assets/extraction.schema.json) defines record structure; the bundled checker additionally enforces cross-record and page-range constraints. Use machine-readable fields even where the paper does not report an answer.

- `paper_id`, `source_sha256` (exact catalog hash or null for remote full text or abstract only), `status` (complete or limited), `sections_read` (array of meaningful section names), `objective`, `methods`, `context` and `quality` (strings or null), `limitations` and `unavailable` (arrays of strings), `domain_details` (object, optional specialist fields and evidence IDs).
- `evidence` is an array. Each entry has a unique within-paper `id`, `kind` (reported_finding, author_interpretation, reviewer_interpretation, or method), `statement` (precise paraphrase, with metrics, units, denominators, conditions and uncertainties as relevant), and `locator` (object). The locator has `page_start` and `page_end` (physical PDF pages starting at 1, both null for abstract-only evidence), `section` and `element` (section and exact equation/table/figure/paragraph or null), and `abstract_only` (boolean). Use the exact physical pages and, when useful, printed page labels in `element`. Cite page ranges only as wide as needed. For a reviewer inference, locate its source premises; cross-paper inferences belong in the matrix. For an abstract-only source, set `abstract_only` true and section to Abstract, use only statements explicitly supported there, and supply no page numbers when an actual PDF was unavailable.
- Use `limited` when text is incomplete, unreadable or abstract-only and document the restriction in `limitations`. Do not mark an unread paper as complete. Do not create unsupported evidence entries just to fill the template. Record genuinely unreported details in `unavailable`.
- Persist a finished extraction directly after reading each paper or batch. For partial intermediate work save separately from the canonical file until it can describe the actual completed/limited evidence. Inspect original rendered pages where necessary, and record material from them with the corresponding page and element.

## Evidence matrix and references

`evidence-matrix.json` is an array of synthesis claim objects:

- `id` (C-number), `question` (string), `statement` (string), `scope` (string describing conditions, limitations or uncertainty), `kind` (finding, comparison, interpretation, or gap).
- `links` is an array of objects with `paper_id`, `evidence_id`, and `relation` (supports, contradicts, or context). Include evidence for key scientific claims and opposing results. An interpretation draws on original evidence through these links, even if it is a new synthesis.
- `gap_search_ids` is an array of targeted search IDs for gap claims, empty otherwise. When no external search is permitted or possible, qualify the gap to the corpus in `scope`. If a gap has no targeted searches, also set the string field `gap_search_limitation` to explain why.

`references.bib` contains verified bibliographic entries for included papers, with stable paper IDs as citekeys. Produce via the bundled BibTeX exporter (or equivalent deterministic output), using only verified bibliographic fields. The final Word references include every actually cited source; the research BibTeX file may additionally cover included but uncited papers. Keep actual citation-to-paper mapping in the verification report. For incomplete metadata, preserve verifiable fields and explicitly record limitations.

## Verification report

`verification.json` is an object with `date` (ISO date/time), `cited_paper_ids` (array of actual DOCX citation IDs), and `checks` (array of objects with `area`, `status` — pass, fail or limited — and `details` explaining what was verified, by whom or what method, source locators for important checks, and remaining problems). Required areas are coverage, bibliography, extraction, scientific, citations, and document. Include any independent review scope and checks. Update after inspecting the final document and any revisions. Structural pass does not imply scientific pass.

## Resume and update

- Reopen the existing protocol and records. For a legacy review without these records, inventory its existing PDFs and bibliography, recover metadata and evidence notes where verifiable, and initialize the new records. Do not reconstruct search queries or completed reading from guesses. Verify sources using the inventory command or equivalent fingerprinting. Reuse completed searches, verified metadata, screening decisions and current extractions when restrictions and eligibility have not changed.
- Do not recycle IDs or overwrite external PDFs. Merge new search results into existing records, use next unused IDs, append search history, and update relevant screening decisions. Record protocol or decision changes. Remote full text has no local fingerprint; verify its source/version before reusing its extraction and disclose the lack of a local copy. If an included PDF has changed, verify version/metadata and re-read affected evidence; update the catalog hash and regenerate the corresponding extraction only after reading that version. If removed or no longer eligible, revise screening and remove or archive affected claims, regenerate references, and re-check citations. Keep superseded extractions out of the active extraction directory (archive only when useful).
- After interruption, continue at the earliest incomplete gate or batch; use pending status/absent extraction files to identify work remaining. Re-run later gates after relevant revisions, even when the document already exists. In a parallel run, one coordinator updates shared files; each paper extraction has one writer. Write completed JSON records to temporary sibling files and replace atomically when possible.

## Commands

From any working directory, use the path to the bundled script. It uses Python 3.9+ standard library only.

```text
python <skill>/scripts/review_tools.py inventory <pdf-directory>
python <skill>/scripts/review_tools.py check <review-folder> --stage screening
python <skill>/scripts/review_tools.py check <review-folder> --stage extraction
python <skill>/scripts/review_tools.py check <review-folder> --stage synthesis
python <skill>/scripts/review_tools.py bibtex <review-folder>
python <skill>/scripts/review_tools.py check <review-folder> --stage final
```

Inventory returns JSON with file paths relative to the inventory directory, byte sizes, SHA-256 hashes, PDF header indicators, errors and identical-file groups. An indicator is not a PDF validity check; open the document. The staged check stops at the first structural failure and exits nonzero; fix the record and run again. It checks schema essentials, record relationships, source hashes, evidence locators, and final record/BibTeX consistency. It does not open scientific publications, verify online identity, interpret prose citations, or assess scientific accuracy. Use the original-source verification process regardless of whether the script is available. BibTeX export writes the workspace's references.bib from verified included catalog entries, and can be rerun after updates.
