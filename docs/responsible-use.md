# Responsible Use and Data Governance

## Source provenance

Every source is classified as scholarly metadata, a user-uploaded local document or a synthetic demonstration record. Demo records are not publications and must never be cited as real research. OpenAlex metadata may be incomplete or inaccurate and should be checked against the publisher or repository record.

## Evidence and claims

Relevance ranking is a triage mechanism. It does not assess study design, risk of bias, sample quality, statistical validity or causal inference. Extracted passages should be checked in the full source and interpreted in context. Citation-marker validation confirms only that a marker points to a record in the current report.

## Model-assisted synthesis

Local deterministic synthesis is the default. If an external model provider is configured, retrieved excerpts and the research question are sent to that provider. Users must review the provider's data handling terms and must not submit confidential, restricted or personally identifiable information without appropriate approval.

## Uploaded documents

PDF, TXT and Markdown text is extracted in memory. Original uploaded files are not saved by this application. The database stores report metadata and selected text excerpts. A production deployment should define retention periods, access controls, encryption, deletion procedures and backup policies.

## Human oversight

The platform does not replace expert review, librarian support, formal systematic-review methods, institutional ethics review or legal and professional advice. It should not be used as the sole basis for clinical, legal, financial, employment or other high-impact decisions.

## Security considerations

The current reference implementation is designed for a trusted local or controlled demonstration environment. Before public deployment, add authentication, authorisation, per-user database isolation, rate limiting, request-size controls, secure secret management, HTTPS, audit retention, dependency scanning and operational monitoring.
