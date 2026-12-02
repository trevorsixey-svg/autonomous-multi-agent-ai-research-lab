# AUTONOMOUS RESEARCH LAB
### Multi-Agent AI Research & Evidence Intelligence Platform

> **Access note:** Anonymous requests currently redirect to Streamlit Community Cloud sign-in. To make this application publicly viewable, change its Sharing setting to **This app is public and searchable** in Streamlit Community Cloud.


<p>
  <a href="https://autonomous-multi-agent-ai-research-lab-duf6guwddhqxlem6hvuzvq.streamlit.app/"><img src="https://img.shields.io/badge/App%20URL-Sign--in%20required-64748B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit app URL; sign-in currently required"></a>
  <a href="https://github.com/trevorsixey-svg/autonomous-multi-agent-ai-research-lab/actions"><img src="https://img.shields.io/badge/GitHub%20Actions-CI-2088FF?style=for-the-badge&logo=githubactions&logoColor=white" alt="GitHub Actions"></a>
</p>

<p>
  <a href="https://autonomous-multi-agent-ai-research-lab-duf6guwddhqxlem6hvuzvq.streamlit.app/"><img src="https://img.shields.io/badge/Streamlit%20App%20URL-Sign--in%20required-64748B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit app URL; sign-in currently required"></a>
  <a href="https://github.com/trevorsixey-svg/autonomous-multi-agent-ai-research-lab/actions/workflows/ci.yml"><img src="https://github.com/trevorsixey-svg/autonomous-multi-agent-ai-research-lab/actions/workflows/ci.yml/badge.svg" alt="Research Python CI"></a>
  <a href="https://github.com/trevorsixey-svg/autonomous-multi-agent-ai-research-lab/actions/workflows/frontend.yml"><img src="https://github.com/trevorsixey-svg/autonomous-multi-agent-ai-research-lab/actions/workflows/frontend.yml/badge.svg" alt="Research Frontend CI"></a>
</p>

An extensible research workbench that coordinates specialised AI agents to plan a research question, discover scholarly literature, retrieve relevant passages, review evidence traceability, synthesise findings and audit citations.

> **Research integrity first:** the default demonstration mode uses explicitly synthetic records. It never presents those records as real publications. Live scholarly discovery uses the public OpenAlex works API. Retrieved metadata and excerpts are research aids, not proof that a claim is correct.

## Platform capabilities

- **Multi-agent orchestration:** a LangGraph workflow coordinates the planner, discovery, evidence extraction, critical review, synthesis and citation-audit agents.
- **Scholarly discovery:** search OpenAlex for publication metadata, authors, publication years, DOI links and available abstracts.
- **Document research:** upload PDF, TXT or Markdown documents for local extraction and evidence mapping.
- **Retrieval-augmented workflow:** TF-IDF retrieval ranks source records and passages against the research question.
- **Evidence traceability:** each extracted passage is linked to its originating source record.
- **Critical review:** identify missing evidence, interpretation risks and limitations before synthesis.
- **Citation auditing:** validate in-report source markers against the retrieved source register and distinguish scholarly metadata from user-uploaded documents.
- **Research report exports:** generate print-ready HTML or complete JSON reports with source registers, evidence passages, reviewed claims, limitations and citation-audit details.
- **Comparative research review:** compare two saved runs across source mix, evidence volume, claim traceability and workflow-completeness indicators.
- **Persistent research history:** SQLite stores reports and agent events across application restarts.
- **Interactive interfaces:** Streamlit research workbench and FastAPI REST service.
- **Reproducible operation:** deterministic demo mode, automated tests, Docker support and GitHub Actions CI.


## Premium SaaS frontend

The dedicated Next.js application in **frontend/** provides a multi-agent research workspace alongside the existing Streamlit interface. It connects to the same FastAPI service and LangGraph workflow.

### Local development

Start the API from the repository root:

    python -m pip install -r requirements-dev.txt
    uvicorn research_lab.api:app --reload --host 127.0.0.1 --port 8000

In another terminal:

    cd frontend
    npm install
    cp .env.example .env.local
    npm run dev

Open http://localhost:3000. Set RESEARCH_API_URL in frontend/.env.local to the FastAPI base URL. The Next.js server proxies API requests.

### Production deployment

Deploy frontend/ as a separate Next.js application. Use frontend as the root directory and configure RESEARCH_API_URL to the HTTPS FastAPI service URL. See frontend/README.md.

The existing Streamlit application remains available as the original research interface.

## Agent workflow

Research question → Research Planner → Discovery Agent → Evidence Retrieval Agent → Critical Reviewer → Synthesis Agent → Citation Auditor → Persistent Research Report

The graph is sequential and observable. Each agent emits a status event and a concise execution summary. The workflow is designed so that additional specialist agents and source connectors can be introduced without rewriting the application interface.

## Technology

Python · LangGraph · Streamlit · FastAPI · Pydantic · scikit-learn · OpenAlex · SQLite · Plotly · Docker · GitHub Actions

## Quick start

Requires Python 3.11 or newer.

1. Clone the repository and enter the project directory.
2. Create and activate a virtual environment.
3. Install dependencies with **python -m pip install -r requirements-dev.txt**.
4. Start the interface with **streamlit run app.py**.
5. Open the local Streamlit address shown in the terminal.

The default workspace opens in deterministic demo mode. Select live scholarly discovery to query OpenAlex. No paid API key is required for either mode.

### Windows PowerShell

- **python -m venv .venv**
- **.venv\Scripts\Activate.ps1**
- **python -m pip install -r requirements-dev.txt**
- **streamlit run app.py**

### macOS and Linux

- **python -m venv .venv**
- **source .venv/bin/activate**
- **python -m pip install -r requirements-dev.txt**
- **streamlit run app.py**

## Run the API

Start the REST service with **uvicorn research_lab.api:app --host 127.0.0.1 --port 8000**.

- Health check: **GET /health**
- Submit a research run: **POST /research**
- List saved runs: **GET /runs**
- Retrieve a report: **GET /runs/{run_id}**

Interactive API documentation is available at **/docs**.

## Optional OpenAI synthesis

The platform works without a paid model provider. To enable optional model-assisted synthesis, install the OpenAI extra with **python -m pip install -e ".[llm]"**, then set:

- **AI_PROVIDER=openai**
- **OPENAI_API_KEY=your-key**
- **OPENAI_MODEL=gpt-4o-mini** (or another model available to your account)
- **OPENAI_BASE_URL** is optional for an OpenAI-compatible endpoint.

The model receives retrieved source excerpts and is instructed to use only the supplied evidence. The citation auditor checks source markers, but automated checks cannot guarantee that a generated interpretation is correct. Human review remains necessary.

## Document handling and privacy

Uploaded documents are extracted and processed locally by the application. They are stored in the research report only as source metadata and selected evidence excerpts; the original uploaded file is not written to the database. In optional OpenAI mode, retrieved excerpts may be sent to the configured model provider for synthesis. Do not upload confidential, restricted or personal data unless the deployment and provider arrangements have been approved for that data.

## Repository structure

- **app.py** — Streamlit research workbench.
- **research_lab/agents.py** — specialist agent logic.
- **research_lab/orchestrator.py** — LangGraph workflow.
- **research_lab/sources.py** — OpenAlex, local-document and synthetic demo sources.
- **research_lab/retrieval.py** — relevance ranking and evidence extraction.
- **research_lab/providers.py** — local and optional OpenAI text providers.
- **research_lab/storage.py** — persistent SQLite research history.
- **research_lab/api.py** — FastAPI service.
- **tests/** — automated platform and API tests.
- **docs/** — architecture, workflow, evaluation, deployment and responsible-use notes.

## Quality and evaluation

Run **python -m pytest -q** and **ruff check .**. GitHub Actions runs both checks across Python 3.11, 3.12 and 3.13.

The platform's workflow quality indicator measures operational completeness and traceability signals. It is not a measure of scientific truth, source quality, peer-review status or completeness of a systematic review.

## Responsible-use boundaries

- OpenAlex metadata availability varies; some records do not include abstracts.
- Search ranking is relevance-oriented and is not a formal quality appraisal.
- Citation-marker validation does not establish that a source supports the associated claim.
- Uploaded documents are not independently authenticated.
- Demo records are synthetic and must never be cited as real publications.
- The platform does not replace a librarian, subject expert, systematic-review protocol or human research judgement.

See the documentation in **docs/** for architecture, agent workflow, evaluation, deployment and governance boundaries.

## Licence

MIT. See LICENSE.
