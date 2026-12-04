# Contributing

## Development process

1. Open an issue describing the research workflow or engineering change.
2. Create a focused branch.
3. Add or update tests for source provenance, retrieval, citation validation, storage, API behaviour or report generation.
4. Update agent-workflow, API, evaluation or responsible-use documentation when behaviour changes.
5. Submit a pull request with validation results and known limitations.

## Local validation

Python service:

```bash
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -q
ruff check .
```

Next.js frontend:

```bash
cd frontend
npm install
npm run typecheck
npm run build
```

## Data and security requirements

- Use public scholarly metadata, synthetic examples or documents you are authorised to process.
- Never commit API keys, private documents, confidential research, personal information or employer-owned data.
- Preserve source provenance and distinguish synthetic demonstration records from real publications.
- Do not imply that relevance ranking, citation-marker validation or model-assisted synthesis establishes research quality or truth.
- Document when a change sends content to an external provider or changes retention behaviour.

Pull requests should describe the affected research stage, validation, provider/data implications and limitations.
