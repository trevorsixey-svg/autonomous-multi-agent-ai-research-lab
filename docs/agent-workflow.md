# Agent Workflow

## 1. Research Planner

Converts the user's question into five explicit stages: scope definition, discovery, retrieval, critical review and synthesis. The current planner is deterministic; it is intentionally easy to inspect and test.

## 2. Discovery Agent

Uses OpenAlex in live mode to retrieve scholarly work metadata and available abstracts. In demo mode it selects synthetic records whose titles and provenance clearly identify them as demonstration data. Uploaded documents are treated as local source records.

## 3. Evidence Retrieval Agent

Applies TF-IDF vectorisation and cosine similarity to rank source text and sentence-level passages against the research question. Each evidence item retains the source identifier and relevance score.

## 4. Critical Reviewer

Creates traceable review items from extracted passages and records limitations. Traceability means that a passage points to a retrieved record; it does not establish that the passage is methodologically sound or that it supports a broader claim.

## 5. Synthesis Agent

The default local provider produces a deterministic evidence map. The optional OpenAI provider receives the question and retrieved excerpts, with instructions to retain source markers and avoid unsupported claims. The report retains the excerpts used for synthesis.

## 6. Citation Auditor

Checks each [S#] marker against the ordered source register. It identifies invalid markers and distinguishes scholarly records, local documents and synthetic demo records. It does not independently authenticate a DOI or verify that a cited source substantiates a sentence.

## 7. Research Archive

Persists the report and ordered agent events to SQLite. Run identifiers allow reports to be retrieved through the interface or API.

## Failure handling

Discovery errors are returned to the interface or API rather than silently replaced with synthetic evidence. Empty abstracts produce a warning and a report that does not invent substantive findings. Demo-mode outputs are always labelled as synthetic.
