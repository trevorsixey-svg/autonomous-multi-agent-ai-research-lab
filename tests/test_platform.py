import sqlite3

import pytest
from fastapi.testclient import TestClient

from research_lab.agents import CitationAuditAgent, ResearchPlannerAgent
from research_lab.models import LocalDocument, ResearchRequest, SourceRecord
from research_lab.orchestrator import run_research
from research_lab.providers import LocalTextProvider
from research_lab.retrieval import extract_evidence, rank_sources
from research_lab.sources import demo_sources, documents_to_sources, reconstruct_abstract
from research_lab.storage import RunStore


def test_planner_returns_auditable_stages():
    plan = ResearchPlannerAgent().run("How should evidence quality be evaluated?")
    assert len(plan) == 5
    assert "source discovery" in plan[1].lower()


def test_openalex_abstract_reconstruction_restores_word_order():
    inverted = {"Evidence": [0], "supports": [1, 4], "a": [2], "claim": [3]}
    assert reconstruct_abstract(inverted) == "Evidence supports a claim supports"


def test_openalex_abstract_reconstruction_handles_missing_data():
    assert reconstruct_abstract(None) == ""


def test_demo_records_are_explicitly_synthetic():
    sources = demo_sources()
    assert len(sources) >= 3
    assert all(source.is_demo for source in sources)
    assert all(source.source_type == "demo" for source in sources)
    assert all("synthetic demonstration" in source.title.lower() for source in sources)


def test_local_documents_keep_user_supplied_provenance():
    docs = [
        LocalDocument(
            name="notes.md",
            content="A sufficiently long research note about evidence traceability.",
        )
    ]
    sources = documents_to_sources(docs)
    assert sources[0].source_type == "local_document"
    assert sources[0].provider == "User-uploaded document"
    assert sources[0].title == "notes.md"


def test_source_ranking_returns_descending_relevance():
    sources = [
        SourceRecord(
            source_id="A",
            title="Retrieval augmented generation evaluation",
            abstract="Evaluation methods assess retrieval relevance and grounded answers.",
            provider="test",
            source_type="local_document",
        ),
        SourceRecord(
            source_id="B",
            title="Marine biodiversity",
            abstract="Coral reefs support diverse marine ecosystems.",
            provider="test",
            source_type="local_document",
        ),
    ]
    ranked = rank_sources("How can retrieval augmented generation be evaluated?", sources)
    assert ranked[0][0].source_id == "A"
    assert ranked[0][1] >= ranked[1][1]


def test_evidence_passages_retain_source_identifiers():
    sources = demo_sources()
    evidence = extract_evidence("How can evidence traceability be audited?", sources)
    assert evidence
    assert all(item.source_id in {source.source_id for source in sources} for item in evidence)


def test_citation_auditor_detects_valid_and_invalid_markers():
    sources = demo_sources()
    audit = CitationAuditAgent().run("A statement [S1] and another [S9].", [], sources)
    assert audit["valid_source_markers"] == [1]
    assert audit["invalid_source_markers"] == [9]
    assert audit["marker_integrity"] == "failed"
    assert audit["synthetic_demo_records"] == len(sources)


def test_citation_auditor_warns_for_demo_sources():
    audit = CitationAuditAgent().run("No citations.", [], demo_sources())
    assert audit["external_citation_available"] is False
    assert "not real publications" in audit["warning"]


def test_demo_workflow_completes_and_persists_report(tmp_path):
    store = RunStore(tmp_path / "research.sqlite")
    request = ResearchRequest(
        question="How can a research workflow preserve evidence traceability?",
        mode="demo",
    )
    report = run_research(request, store=store, text_provider=LocalTextProvider())
    assert report.status == "completed-with-warnings"
    assert report.sources
    assert report.sources[0].is_demo
    assert "synthetic demonstration corpus" in report.executive_summary.lower()
    assert len(report.agent_events) >= 6
    saved = store.get_report(report.run_id)
    assert saved is not None
    assert saved.run_id == report.run_id
    assert len(store.get_agent_events(report.run_id)) == len(report.agent_events)


def test_local_document_workflow_creates_traceable_findings(tmp_path):
    store = RunStore(tmp_path / "local.sqlite")
    document = LocalDocument(
        name="evaluation-notes.md",
        content=(
            "Retrieval evaluation should measure whether the retrieved passages are relevant "
            "to the question. Grounded answer evaluation should check whether generated claims "
            "are supported by the retrieved evidence. Human review remains important."
        ),
    )
    request = ResearchRequest(
        question="How should retrieval and grounded answer quality be evaluated?",
        mode="demo",
        documents=[document],
    )
    report = run_research(request, store=store, text_provider=LocalTextProvider())
    assert report.sources[0].source_type == "local_document"
    assert report.evidence
    assert report.claims
    assert report.citation_audit["local_documents"] == 1
    assert report.citation_audit["marker_integrity"] == "passed"


def test_run_store_orders_and_limits_history(tmp_path):
    store = RunStore(tmp_path / "history.sqlite")
    for index in range(3):
        request = ResearchRequest(
            question=f"What is evidence traceability in research {index}?"
        )
        run_research(request, store=store, text_provider=LocalTextProvider())
    history = store.list_runs(limit=2)
    assert len(history) == 2
    assert history[0]["created_at"] >= history[1]["created_at"]


def test_api_health_and_research_endpoint(tmp_path):
    import research_lab.api as api_module

    api_module.store = RunStore(tmp_path / "api.sqlite")
    client = TestClient(api_module.app)
    assert client.get("/health").json()["status"] == "ok"
    response = client.post(
        "/research",
        json={
            "question": "How does a transparent research workflow operate?",
            "mode": "demo",
            "max_sources": 5,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["run_id"]
    assert body["mode"] == "demo"
    assert client.get(f"/runs/{body['run_id']}").status_code == 200
    assert client.get("/runs").status_code == 200


def test_api_rejects_short_questions():
    import research_lab.api as api_module

    client = TestClient(api_module.app)
    response = client.post("/research", json={"question": "short"})
    assert response.status_code == 422


def test_request_rejects_more_than_five_local_documents():
    documents = [
        LocalDocument(
            name=f"doc-{index}.txt",
            content="A document with enough content for testing.",
        )
        for index in range(6)
    ]
    try:
        ResearchRequest(
            question="How should multiple research documents be analysed?",
            documents=documents,
        )
    except ValueError:
        return
    raise AssertionError("More than five local documents should be rejected.")



def test_api_maps_validation_errors_to_unprocessable_entity(monkeypatch):
    import research_lab.api as api_module

    monkeypatch.setattr(
        api_module,
        "run_research",
        lambda *args, **kwargs: (_ for _ in ()).throw(ValueError("invalid research input")),
    )
    client = TestClient(api_module.app)
    response = client.post(
        "/research",
        json={"question": "How can evidence traceability be preserved?", "mode": "demo"},
    )
    assert response.status_code == 422
    assert response.json()["detail"] == "invalid research input"


def test_api_maps_unexpected_workflow_errors_to_bad_gateway(monkeypatch):
    import research_lab.api as api_module

    monkeypatch.setattr(
        api_module,
        "run_research",
        lambda *args, **kwargs: (_ for _ in ()).throw(TypeError("unexpected failure")),
    )
    client = TestClient(api_module.app)
    response = client.post(
        "/research",
        json={"question": "How can evidence traceability be preserved?", "mode": "demo"},
    )
    assert response.status_code == 502
    assert "Research workflow failed" in response.json()["detail"]


def test_api_returns_not_found_for_unknown_run(monkeypatch):
    import research_lab.api as api_module

    monkeypatch.setattr(api_module.store, "get_report", lambda run_id: None)
    client = TestClient(api_module.app)
    response = client.get("/runs/unknown-run")
    assert response.status_code == 404



def test_run_store_connection_context_closes_and_rolls_back(tmp_path):
    store = RunStore(tmp_path / "connection-lifecycle.sqlite")

    with store._connect() as connection:
        connection.execute("CREATE TABLE rollback_probe (value TEXT)")

    with pytest.raises(RuntimeError, match="force rollback"):
        with store._connect() as connection:
            connection.execute("INSERT INTO rollback_probe (value) VALUES (?)", ("uncommitted",))
            raise RuntimeError("force rollback")

    with store._connect() as verification:
        assert verification.execute("SELECT COUNT(*) FROM rollback_probe").fetchone()[0] == 0

    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        connection.execute("SELECT 1")
