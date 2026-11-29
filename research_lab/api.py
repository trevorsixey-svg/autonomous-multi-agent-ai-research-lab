"""FastAPI endpoints for research execution and report retrieval."""

from fastapi import FastAPI, HTTPException

from research_lab.models import ResearchReport, ResearchRequest
from research_lab.orchestrator import run_research
from research_lab.storage import RunStore

app = FastAPI(
    title="Autonomous Research Lab API",
    version="1.0.0",
    description="Multi-agent scholarly discovery, evidence retrieval and citation auditing API.",
)
store = RunStore()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "autonomous-research-lab", "storage": "sqlite"}


@app.post("/research", response_model=ResearchReport)
def create_research_run(request: ResearchRequest) -> ResearchReport:
    try:
        return run_research(request, store=store)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Research workflow failed: {exc}") from exc


@app.get("/runs")
def list_research_runs(limit: int = 50) -> list[dict]:
    return store.list_runs(limit=limit)


@app.get("/runs/{run_id}", response_model=ResearchReport)
def get_research_run(run_id: str) -> ResearchReport:
    report = store.get_report(run_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Research run not found.")
    return report
