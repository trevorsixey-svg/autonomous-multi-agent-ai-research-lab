# Autonomous Research Lab — SaaS Frontend

Dedicated Next.js research workspace for the existing LangGraph and FastAPI backend.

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
