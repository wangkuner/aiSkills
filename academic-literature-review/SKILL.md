---
name: academic-literature-review
description: Conduct reproducible academic literature reviews, related-work surveys, and research background chapters using scholarly discovery, a local PDF corpus, or both. Read and critically synthesize original publications, preserve traceable scientific evidence and citations, and deliver a comprehensive Word (.docx) review.
---

# Academic Literature Review

Deliver a critical, cited review grounded in original publications, with an auditable research workspace.

## Choose the execution mode

- **Discovery:** Search scholarly databases, select relevant papers, and download accessible full texts into the review workspace's `pdfs/` folder.
- **Local corpus:** Review the supplied PDF directory in place. Observe any restrictions on external searching, metadata lookups, and downloads. If the corpus is specified as exclusive, perform no external research. Only make external metadata lookups in local mode when permitted.
- **Hybrid:** Inventory and review the supplied corpus, then search for additional literature within the user's restrictions.

Use the requested mode and research boundaries. If a PDF directory is supplied with no request for broader discovery, default to local corpus mode. Otherwise default to discovery. Leave source PDFs and external reference libraries untouched except for explicitly requested changes. Follow access controls.

## Workflow and quality gates

1. **Protocol and workspace.** Establish the question, scope, inclusion/exclusion criteria, intended audience, citation style, date range, search permissions, and review type. Default to a transparent narrative review. Claim systematic or scoping methodology only when the required protocol and reporting were actually applied. Ask only about material ambiguities. For substantial reviews (including incremental or comprehensive reviews), maintain all records defined in [research records](references/research-records.md) from the start. For smaller reviews scale the process while preserving source traceability. Use the supplied output directory or a named topic folder.
2. **Discover, inventory, and screen.** Follow [discovery and screening](references/discovery.md). Record exact searches and results, deduplicate, screen consistently, verify metadata and obtain readable PDFs. Gate before extraction: each candidate has a stable ID and screening decision or explicit pending reason; included sources have verified bibliographic evidence and full text or a documented exception. Search coverage is assessed against the protocol and limitations.
3. **Extract.** Read included PDFs, including methods, results, and limitations. Use the [record formats](references/research-records.md#paper-extractions) and [extraction template](assets/extraction-template.json). Record every important finding with a source locator, distinguish author interpretations from reviewer interpretations, inspect rendered pages where text extraction is unreliable, and identify information that remains unavailable. Use the available PDF skill if applicable. Gate before synthesis: every included source has a current extraction or documented limitation, with locators for usable scientific evidence. For engineering, numerical methods, computational mechanics, simulation, or robotics, consult [technical analysis](references/engineering.md).
4. **Synthesize and verify.** Build the evidence matrix around research questions, competing methods and findings. Compare conditions and evidence quality. For each proposed gap, conduct a targeted disconfirmation search if permitted, recording results, or qualify it explicitly to the local corpus. Never infer field-wide absence from an incomplete corpus. Follow [synthesis and verification](references/synthesis.md). Gate before writing: important claims link to evidence, competing evidence is considered, comparisons are fair, and gaps and uncertainties are appropriately qualified.
5. **Write and deliver.** Produce an editable `literature-review.docx` (or requested filename), with academic heading styles, scope and search methods, themed critical synthesis, discussion, gaps, conclusions, and complete references in the requested or consistent author-date style. Include comparison tables when useful. Use the available document skill if applicable. Keep verified BibTeX references and research records alongside it. Gate before delivery: inspect the actual DOCX, match citations and reference entries, verify important claims and mathematical statements against original pages, and complete the verification report. Report unresolved limitations and actual coverage.

## Reuse and automation

Read [research records](references/research-records.md) for filenames, field definitions, incremental updates, and command examples. On resume, inspect the existing protocol, records and PDF fingerprints before searching or reading again. Reuse current completed work; revisit affected records when PDFs, scope, or bibliographic identities change. Persist completed batches. Optional parallel paper reading and independent verification are described in [synthesis and verification](references/synthesis.md); use them when authorized and available.

Use [review_tools.py](scripts/review_tools.py) for read-only PDF inventory, deterministic BibTeX export, and staged structural, linking, and fingerprint checks when Python is available. Run checks at workflow gates and resolve failures or record concrete limitations. Scientific verification still requires reading the underlying publications.

Return links to the Word document, research workspace and its sources, reference file, and verification report as applicable. State the actual scope and any material gaps in access, evidence, or verification.
