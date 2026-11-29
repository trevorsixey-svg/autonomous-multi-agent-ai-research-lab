"""LangGraph orchestration for the autonomous research workflow."""

from time import monotonic
from typing import Any
from typing_extensions import TypedDict
from uuid import uuid4

from langgraph.graph import END, START, StateGraph

from research_lab.agents import (
    CitationAuditAgent,
    CriticalReviewAgent,
    DiscoveryAgent,
    EvidenceRetrievalAgent,
    ResearchPlannerAgent,
    SynthesisAgent,
)
from research_lab.models import AgentEvent, ResearchReport, ResearchRequest
from research_lab.providers import TextProvider, get_text_provider
from research_lab.sources import OpenAlexSource
from research_lab.storage import RunStore


class ResearchState(TypedDict, total=False):
    request: ResearchRequest
    run_id: str
    plan: list[str]
    sources: list
    evidence: list
    claims: list
    events: list[AgentEvent]
    executive_summary: str
    key_findings: list[str]
    citation_audit: dict[str, Any]
    limitations: list[str]
    quality_score: float
    report: ResearchReport


def _event(agent: str, summary: str, started: float, status: str = "completed") -> AgentEvent:
    return AgentEvent(
        agent=agent,
        status=status,
        summary=summary,
        duration_ms=max(0, int((monotonic() - started) * 1000)),
    )


def run_research(
    request: ResearchRequest,
    store: RunStore | None = None,
    source_client: OpenAlexSource | None = None,
    text_provider: TextProvider | None = None,
) -> ResearchReport:
    """Execute the agent graph and persist its completed report."""
    active_store = store or RunStore()
    active_source_client = source_client or OpenAlexSource()
    active_provider = text_provider or get_text_provider()
    run_id = str(uuid4())

    def planner_node(state: ResearchState) -> dict:
        started = monotonic()
        plan = ResearchPlannerAgent().run(state["request"].question)
        events = list(state.get("events", []))
        events.append(_event("Research Planner", f"Created {len(plan)} research stages.", started))
        return {"plan": plan, "events": events}

    def discovery_node(state: ResearchState) -> dict:
        started = monotonic()
        sources = DiscoveryAgent().run(state["request"], active_source_client)
        events = list(state.get("events", []))
        events.append(
            _event(
                "Discovery Agent",
                f"Retrieved {len(sources)} source record(s) across scholarly, local or demo inputs.",
                started,
            )
        )
        return {"sources": sources, "events": events}

    def evidence_node(state: ResearchState) -> dict:
        started = monotonic()
        evidence = EvidenceRetrievalAgent().run(
            state["request"].question, state.get("sources", [])
        )
        events = list(state.get("events", []))
        status = "completed" if evidence else "warning"
        events.append(
            _event(
                "Evidence Retrieval Agent",
                f"Selected {len(evidence)} relevant passage(s).",
                started,
                status,
            )
        )
        return {"evidence": evidence, "events": events}

    def review_node(state: ResearchState) -> dict:
        started = monotonic()
        claims, limitations = CriticalReviewAgent().run(
            state.get("evidence", []),
            state.get("sources", []),
            state["request"].include_review,
        )
        events = list(state.get("events", []))
        events.append(
            _event("Critical Reviewer", f"Prepared {len(claims)} traceable review item(s).", started)
        )
        return {"claims": claims, "limitations": limitations, "events": events}

    def synthesis_node(state: ResearchState) -> dict:
        started = monotonic()
        summary, findings = SynthesisAgent().run(
            state["request"].question,
            state.get("sources", []),
            state.get("evidence", []),
            active_provider,
        )
        events = list(state.get("events", []))
        events.append(
            _event("Synthesis Agent", f"Produced a summary and {len(findings)} source-linked finding(s).", started)
        )
        return {
            "executive_summary": summary,
            "key_findings": findings,
            "events": events,
        }

    def audit_node(state: ResearchState) -> dict:
        started = monotonic()
        audit = CitationAuditAgent().run(
            state.get("executive_summary", ""),
            state.get("key_findings", []),
            state.get("sources", []),
        )
        events = list(state.get("events", []))
        status = "completed" if audit["marker_integrity"] == "passed" else "warning"
        events.append(
            _event(
                "Citation Auditor",
                f"Checked {audit['source_markers_found']} source marker(s); "
                f"{len(audit['invalid_source_markers'])} invalid marker(s).",
                started,
                status,
            )
        )
        return {"citation_audit": audit, "events": events}

    def persistence_node(state: ResearchState) -> dict:
        started = monotonic()
        sources = state.get("sources", [])
        evidence = state.get("evidence", [])
        claims = state.get("claims", [])
        audit = state.get("citation_audit", {})
        scholarly = audit.get("scholarly_records", 0)
        valid_markers = len(audit.get("valid_source_markers", []))
        marker_total = audit.get("source_markers_found", 0)
        marker_score = valid_markers / marker_total if marker_total else 0.0
        evidence_score = min(len(evidence) / 6, 1.0)
        source_score = min(scholarly / 5, 1.0)
        review_score = min(len(claims) / 5, 1.0) if claims else 0.0
        quality = round(
            100 * (0.35 * evidence_score + 0.25 * marker_score + 0.25 * source_score + 0.15 * review_score),
            1,
        )
        limitations = list(state.get("limitations", []))
        if state["request"].mode == "demo":
            limitations.append(
                "This run used synthetic demonstration records; its score and outputs are not research findings."
            )
        if not scholarly:
            limitations.append(
                "No external scholarly records were included. Source-marker checks are not external source verification."
            )
        report = ResearchReport(
            run_id=state["run_id"],
            question=state["request"].question,
            mode=state["request"].mode,
            status="completed-with-warnings"
            if limitations or not evidence
            else "completed",
            plan=state.get("plan", []),
            executive_summary=state.get("executive_summary", ""),
            key_findings=state.get("key_findings", []),
            sources=sources,
            evidence=evidence,
            claims=claims,
            agent_events=state.get("events", []),
            citation_audit=audit,
            limitations=limitations,
            quality_score=quality,
        )
        events = list(state.get("events", []))
        events.append(_event("Research Archive", "Persisted report and agent events to SQLite.", started))
        report.agent_events = events
        active_store.save_report(report)
        return {"quality_score": quality, "report": report, "events": events}

    workflow = StateGraph(ResearchState)
    workflow.add_node("planner", planner_node)
    workflow.add_node("discovery", discovery_node)
    workflow.add_node("evidence", evidence_node)
    workflow.add_node("review", review_node)
    workflow.add_node("synthesis", synthesis_node)
    workflow.add_node("audit", audit_node)
    workflow.add_node("persistence", persistence_node)
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "discovery")
    workflow.add_edge("discovery", "evidence")
    workflow.add_edge("evidence", "review")
    workflow.add_edge("review", "synthesis")
    workflow.add_edge("synthesis", "audit")
    workflow.add_edge("audit", "persistence")
    workflow.add_edge("persistence", END)

    graph = workflow.compile()
    final_state = graph.invoke(
        {
            "request": request,
            "run_id": run_id,
            "events": [],
            "limitations": [],
        }
    )
    return final_state["report"]
