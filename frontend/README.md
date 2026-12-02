# Autonomous Research Lab — SaaS Frontend

Dedicated Next.js research workspace for the existing LangGraph and FastAPI backend.

## Deployment readiness

The Next.js frontend source is ready and its GitHub type-check/production-build workflow passes. A public frontend URL has not yet been configured. To deploy, open [Vercel New Project](https://vercel.com/new), import this existing GitHub repository, set the Root Directory to `frontend`, and use the Next.js framework preset.

Set the production environment variable `RESEARCH_API_URL` to the base URL of the separately hosted HTTPS FastAPI service. The API must be deployed and its `/health` endpoint verified before the frontend can provide live data. Do not use the Streamlit application URL as the API URL.

Before exposing the API publicly, add request rate limits, restrict mutation/upload endpoints for the public demo, and choose a persistence strategy. The current backend uses SQLite and does not provide authenticated user accounts; a free host's ephemeral filesystem may lose saved state after a restart.

## Local development

Start the FastAPI service from the repository root:

    python -m pip install -r requirements-dev.txt
    uvicorn research_lab.api:app --reload --host 127.0.0.1 --port 8000

In another terminal:

    cd frontend
    npm install
    cp .env.example .env.local
    npm run dev

Open http://localhost:3000. Set RESEARCH_API_URL in frontend/.env.local to the FastAPI base URL. The Next.js server proxies API calls.

## Production deployment

Deploy frontend/ as a separate Next.js application. Use frontend as the root directory and configure RESEARCH_API_URL to the HTTPS FastAPI service URL. Deploy the Python API separately.

## Product workspaces

- Research Desk with agent workflow status and saved-run overview.
- New Research form with demo or live OpenAlex discovery mode.
- Agent execution timeline and report synthesis.
- Source library with DOI and publication metadata.
- Evidence excerpts and traceability review.
- Citation audit, claims and limitations.
- Persistent run history backed by the existing SQLite store.

## Research integrity

Demo mode is explicitly labelled and uses synthetic demonstration records. Live mode queries OpenAlex through the existing backend. The local text provider requires no paid API key; optional model-assisted synthesis remains controlled by the backend configuration. Quality scores are workflow-completeness indicators, not measures of factual accuracy or scientific truth.


## Research report exports and comparison

The Research Desk can export the current report as a print-ready HTML document or complete JSON record. HTML exports include the executive summary, key findings, source register, evidence excerpts, reviewed claims, limitations and citation-audit details. Source links are restricted to HTTP(S) destinations and report text is HTML-escaped.

Run History supports search and filters for discovery mode and status. The comparison workspace loads two saved reports and compares workflow scores, source mix, evidence volume, claim traceability and invalid citation markers. These are workflow-completeness indicators; a larger source or evidence count does not establish stronger scientific validity.

The Source Library can be searched by title, author, DOI or provider and filtered by source type.
