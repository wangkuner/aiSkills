# Discovery and screening

## Search plan

Choose field-relevant databases and repositories (for example, PubMed, arXiv, OpenAlex, Semantic Scholar, Crossref, or specialist indexes). Publisher/repository records and the original PDF establish bibliographic identity. Search tools can discover papers, but snippets and generated summaries are insufficient evidence of findings.

- Translate each research question into central concepts, synonyms, acronyms, terminology variants, and search filters. Search foundational work, recent primary studies, and authoritative reviews; balance time periods, disciplines, approaches, and opposing findings.
- Record each executed query verbatim, provider, date, filters, retrieved tool/page results, and candidate IDs in the search history. Capture truncated results, unavailable counts, and provider limitations. Record actual queries and dates for backward/forward citation chasing and targeted follow-up searches too. Do not fabricate searches that were proposed but never executed.
- Local-only reviews inventory the actual supplied corpus, record the inventory activity, and evaluate coverage against that corpus. Use offline bibliographic/title-page evidence. No external searches or metadata lookups unless allowed.
- In hybrid mode, deduplicate local material before discovery. Use the corpus to seed queries and citation chasing. New files belong in the review's `pdfs/` folder.

## Inclusion and identity

Define defensible eligibility criteria before screening (question relevance, population/system, eligible publication or study types, methods, dates, language, minimum evidence and other protocol restrictions). Document revisions and apply them consistently to earlier candidates. Screen title/abstract for relevance and full text for eligibility; record exclusions and inaccessible papers with reasons. Treat pending candidates explicitly. Report material screening disagreements or limitations.

Use distinct stable IDs for bibliographic works. Normalize DOI (strip resolver/prefix and compare case-insensitively) or equivalent identifiers; compare title, authors, year, and versions to confirm duplicates. PDF content hashes locate identical files but different hashes may represent the same work. Keep duplicate candidates in the bibliographic and screening records with a link to the retained ID rather than counting them twice. Prefer an available version of record or most complete legitimate full text and record the version read; keep distinct works from one study or dataset linked by a shared study ID. Distinguish preprints and peer-reviewed work, and check retractions, corrections and superseding versions when access permits.

For each included paper:

- Verify title, authors, year, venue, identifier, and publication status against original title pages or reliable bibliographic records. Record where verification came from and uncertainties.
- Download actual full text from legitimate publisher, repository, author manuscript, or user-authorized access. Name files stably (e.g. `P0001_2024_Smith_topic.pdf`), do not overwrite unrelated files, and verify each opens, corresponds to the work, and is complete enough to read. Reject HTML/login pages presented as PDFs.
- Try alternatives for inaccessible sources if permitted. If a permitted PDF can be read in a remote viewer but cannot be saved after reasonable attempts, record remote_full_text with the PDF URL and an explicit download limitation; cite original page locators and never claim a local copy exists. Otherwise record failure and either exclude with reason or include with an explicit abstract-only exception and limited claims. Do not imply abstract-only papers were read in full. Partial or unreadable PDFs require a documented restriction.

## Stopping and coverage

Review coverage by question, major method, time period, and important contrary evidence. Expand via backward and forward citations, alternative terminology, and targeted searches for poorly covered themes, contradictions, and existing answers to proposed gaps. Stop when coverage is adequate for the protocol and successive targeted searches yield little new eligible evidence, or when the corpus, access, user limits, or available tools prevent further useful search. Document which condition occurred, gaps in coverage, dates searched, result counts where available, and screening totals. A quota or number of results alone is insufficient. A local-only review makes claims about its corpus and does not imply comprehensive external coverage.
