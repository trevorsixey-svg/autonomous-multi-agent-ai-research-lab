"""Validated data contracts shared by agents, API and user interface."""

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class LocalDocument(BaseModel):
    """Text extracted from a user-provided local document."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=240)
    content: str = Field(min_length=1, max_length=150_000)


class ResearchRequest(BaseModel):
    """Input contract for one research workflow."""

    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=12, max_length=2_000)
    mode: Literal["demo", "live"] = "demo"
    max_sources: int = Field(default=8, ge=3, le=15)
    include_review: bool = True
    documents: list[LocalDocument] = Field(default_factory=list, max_length=5)


class SourceRecord(BaseModel):
    """A source record with explicit provenance."""

    source_id: str
    title: str
    authors: list[str] = Field(default_factory=list)
    year: int | None = None
    doi: str | None = None
    url: str | None = None
    abstract: str = ""
    provider: str
    source_type: Literal["scholarly", "local_document", "demo"]
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_demo: bool = False


class EvidenceItem(BaseModel):
    """A retrieved passage linked to a source record."""

    evidence_id: str
    source_id: str
    excerpt: str
    relevance_score: float = Field(ge=0.0, le=1.0)
    source_locator: str | None = None


class ResearchClaim(BaseModel):
    """A source-attributed statement for human interpretation."""

    claim_id: str
    text: str
    evidence_ids: list[str] = Field(default_factory=list)
    traceability_status: Literal["traceable", "needs-review"]
    reviewer_note: str


class AgentEvent(BaseModel):
    """Observable event emitted by a workflow agent."""

    agent: str
    status: Literal["completed", "warning", "failed"]
    summary: str
    duration_ms: int = Field(ge=0)
    occurred_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ResearchReport(BaseModel):
    """Persistable output from one research run."""

    run_id: str
    question: str
    mode: Literal["demo", "live"]
    status: Literal["completed", "completed-with-warnings"]
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    plan: list[str] = Field(default_factory=list)
    executive_summary: str
    key_findings: list[str] = Field(default_factory=list)
    sources: list[SourceRecord] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)
    claims: list[ResearchClaim] = Field(default_factory=list)
    agent_events: list[AgentEvent] = Field(default_factory=list)
    citation_audit: dict[str, Any] = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=list)
    quality_score: float = Field(ge=0.0, le=100.0)
    quality_score_note: str = (
        "Workflow completeness and traceability indicator; not a measure of factual accuracy."
    )
