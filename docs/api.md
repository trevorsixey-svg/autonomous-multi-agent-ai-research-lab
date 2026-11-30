# REST API

Base URL for local development: http://127.0.0.1:8000

## GET /health

Returns service and storage status.

## POST /research

Accepts a ResearchRequest JSON object.

Example body:

    {
      "question": "How should retrieval-augmented generation be evaluated?",
      "mode": "demo",
      "max_sources": 8,
      "include_review": true,
      "documents": []
    }

Set mode to live to search OpenAlex. A request can include up to five local documents; each document requires a name and extracted text content.

## GET /runs?limit=50

Returns saved run summaries. The limit is bounded by the storage layer.

## GET /runs/{run_id}

Returns a full saved ResearchReport or HTTP 404 when the identifier is unknown.

## Errors

- HTTP 422: invalid request, unavailable discovery results or workflow input error.
- HTTP 502: unexpected workflow/provider failure.
- HTTP 404: saved run does not exist.

The API is unauthenticated in this reference implementation and should not be exposed publicly without access controls.


## SaaS workspace integration

The dedicated Next.js frontend consumes the same API routes:

- GET /health — service readiness.
- POST /research — submit a research question and optional local documents.
- GET /runs?limit=50 — list saved reports.
- GET /runs/{run_id} — retrieve the complete report, sources, evidence, claims, agent events and citation audit.

The browser calls a same-origin Next.js proxy. Configure RESEARCH_API_URL on the frontend server to point to the FastAPI service.
