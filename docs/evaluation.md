# Evaluation Protocol

## Evaluation objectives

The project is evaluated as an engineering demonstrator. Evaluation focuses on workflow correctness, provenance, reproducibility, error handling and interface/API behaviour rather than claiming scientific validity.

## Automated checks

- Request validation and document-count limits.
- OpenAlex abstract reconstruction from inverted-index metadata.
- Explicit synthetic-source labelling.
- Source ranking order and evidence-to-source linkage.
- Valid and invalid citation-marker detection.
- End-to-end LangGraph execution.
- SQLite report and agent-event persistence.
- FastAPI health, submission, retrieval and validation endpoints.
- Ruff static lint checks.

## Suggested manual evaluation

1. Run the same demo question twice and compare workflow stages and output structure.
2. Submit a local document and verify that extracted evidence retains the document source identifier.
3. Run a live OpenAlex search and inspect titles, years, author metadata, DOI links and abstract availability against the original records.
4. Test a broad or low-information question and inspect retrieval relevance.
5. Remove or alter a source marker in a test report and confirm that the audit flags it.
6. Test a PDF with scanned images; note that OCR is not included and text extraction may return little or no content.
7. Compare local deterministic synthesis with optional model-assisted synthesis using the same evidence set.

## Interpretation

The workflow quality score is a weighted operational indicator based on evidence availability, marker integrity, scholarly-source presence and review-item coverage. It is not a calibrated measure of research quality, truth, completeness or reproducibility. A high score must not be presented as proof that a report is correct.
