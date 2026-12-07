import sys
import types

import pytest

from research_lab.agents import (
    CriticalReviewAgent,
    DiscoveryAgent,
    SynthesisAgent,
)
from research_lab.models import (
    EvidenceItem,
    LocalDocument,
    ResearchRequest,
    SourceRecord,
)
from research_lab.providers import (
    LocalTextProvider,
    OpenAITextProvider,
    get_text_provider,
)
from research_lab.sources import OpenAlexSource, source_summary


def test_openalex_source_maps_metadata_and_reconstructs_abstract(monkeypatch):
    calls = {}

    class FakeResponse:
        @staticmethod
        def raise_for_status():
            return None

        @staticmethod
        def json():
            return {
                "results": [
                    {
                        "id": "https://openalex.org/W1",
                        "doi": "https://doi.org/10.1234/example",
                        "title": "Evidence Traceability",
                        "publication_year": 2024,
                        "authorships": [
                            {"author": {"display_name": "Author One"}},
                            {"author": {"display_name": "Author Two"}},
                        ],
                        "abstract_inverted_index": {
                            "Evidence": [0],
                            "supports": [1],
                            "claims": [2],
                        },
                        "primary_location": {"landing_page_url": "https://example.org/paper"},
                    },
                    {"title": ""},
                ]
            }

    class FakeClient:
        def __init__(self, timeout, headers):
            calls["timeout"] = timeout
            calls["headers"] = headers

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def get(self, endpoint, params):
            calls["endpoint"] = endpoint
            calls["params"] = params
            return FakeResponse()

    import research_lab.sources as source_module

    monkeypatch.setattr(source_module.httpx, "Client", FakeClient)
    results = OpenAlexSource(timeout=3).search("evidence traceability", limit=4)

    assert len(results) == 1
    assert results[0].source_id == "OA-001"
    assert results[0].doi == "10.1234/example"
    assert results[0].url == "https://doi.org/10.1234/example"
    assert results[0].authors == ["Author One", "Author Two"]
    assert results[0].abstract == "Evidence supports claims"
    assert calls["timeout"] == 3
    assert calls["params"]["per-page"] == 4


def test_source_summary_returns_display_safe_metadata():
    source = SourceRecord(
        source_id="SRC-1",
        title="A research source",
        doi="10.1234/source",
        url="https://example.org/source",
        provider="test",
        source_type="scholarly",
    )
    summary = source_summary(source)
    assert summary == {
        "source_id": "SRC-1",
        "title": "A research source",
        "year": None,
        "provider": "test",
        "source_type": "scholarly",
        "doi": "10.1234/source",
        "url": "https://example.org/source",
    }


def test_discovery_combines_scholarly_and_local_sources():
    scholarly = SourceRecord(
        source_id="OA-1",
        title="Scholarly source",
        abstract="A scholarly abstract.",
        provider="OpenAlex",
        source_type="scholarly",
    )

    class FakeSourceClient:
        def search(self, question, limit):
            assert question == "How should evidence quality be reviewed?"
            assert limit == 3
            return [scholarly]

    request = ResearchRequest(
        question="How should evidence quality be reviewed?",
        mode="live",
        max_sources=3,
        documents=[
            LocalDocument(name="notes.md", content="Local evidence notes with traceable content.")
        ],
    )
    results = DiscoveryAgent().run(request, FakeSourceClient())
    assert [source.source_type for source in results] == ["scholarly", "local_document"]


def test_discovery_raises_when_live_search_and_documents_return_nothing():
    class EmptySourceClient:
        @staticmethod
        def search(question, limit):
            return []

    request = ResearchRequest(
        question="How should evidence quality be reviewed?",
        mode="live",
    )
    with pytest.raises(RuntimeError, match="No source records"):
        DiscoveryAgent().run(request, EmptySourceClient())


def test_critical_review_respects_disabled_and_demo_modes():
    evidence = [
        EvidenceItem(
            evidence_id="EV-1",
            source_id="DEMO-01",
            excerpt="A synthetic evidence passage for testing.",
            relevance_score=0.8,
        )
    ]
    demo = SourceRecord(
        source_id="DEMO-01",
        title="Synthetic example",
        abstract="Synthetic source text.",
        provider="demo",
        source_type="demo",
        is_demo=True,
    )
    agent = CriticalReviewAgent()

    claims, limitations = agent.run(evidence, [demo], enabled=False)
    assert claims == []
    assert "disabled" in limitations[0]

    claims, limitations = agent.run(evidence, [demo], enabled=True)
    assert claims == []
    assert "synthetic" in limitations[0].lower()


def test_synthesis_returns_non_claiming_message_when_no_evidence():
    source = SourceRecord(
        source_id="OA-1",
        title="Metadata only",
        abstract="",
        provider="OpenAlex",
        source_type="scholarly",
    )
    summary, findings = SynthesisAgent().run(
        "How should evidence quality be reviewed?",
        [source],
        [],
        LocalTextProvider(),
    )
    assert findings == []
    assert "no usable abstract" in summary.lower()


def test_synthesis_uses_openai_provider_with_source_markers():
    source = SourceRecord(
        source_id="OA-1",
        title="Scholarly source",
        abstract="A sufficiently detailed source abstract.",
        provider="OpenAlex",
        source_type="scholarly",
    )
    evidence = [
        EvidenceItem(
            evidence_id="EV-1",
            source_id="OA-1",
            excerpt="The source describes a traceable evidence workflow.",
            relevance_score=0.9,
        )
    ]

    class FakeProvider:
        provider_name = "openai"

        def generate(self, prompt):
            assert "The source describes a traceable evidence workflow. [S1]" in prompt
            assert "not quality appraisal" in prompt
            return "The excerpt describes a workflow [S1]."

    summary, findings = SynthesisAgent().run(
        "How should evidence quality be reviewed?",
        [source],
        evidence,
        FakeProvider(),
    )
    assert summary == "The excerpt describes a workflow [S1]."
    assert findings[0].endswith("[S1]")


def test_local_provider_and_provider_selection(monkeypatch):
    monkeypatch.delenv("AI_PROVIDER", raising=False)
    assert isinstance(get_text_provider(), LocalTextProvider)
    assert LocalTextProvider().generate("A prompt") == ""

    monkeypatch.setenv("AI_PROVIDER", "unsupported")
    with pytest.raises(ValueError, match="AI_PROVIDER"):
        get_text_provider()


def test_openai_provider_requires_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        OpenAITextProvider()


def test_openai_provider_reports_missing_optional_package(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setitem(sys.modules, "openai", None)
    with pytest.raises(RuntimeError, match="optional model dependency"):
        OpenAITextProvider()


def test_openai_provider_uses_configured_client_and_model(monkeypatch):
    calls = {}

    class FakeClient:
        def __init__(self, api_key, base_url):
            calls["api_key"] = api_key
            calls["base_url"] = base_url
            self.chat = types.SimpleNamespace(
                completions=types.SimpleNamespace(
                    create=lambda **kwargs: types.SimpleNamespace(
                        choices=[
                            types.SimpleNamespace(
                                message=types.SimpleNamespace(content="Grounded response.")
                            )
                        ]
                    )
                )
            )

    fake_module = types.ModuleType("openai")
    fake_module.OpenAI = FakeClient
    monkeypatch.setitem(sys.modules, "openai", fake_module)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://example.org/v1")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")

    provider = OpenAITextProvider()

    assert provider.model == "test-model"
    assert provider.generate("Use only evidence.") == "Grounded response."
    assert calls == {"api_key": "test-key", "base_url": "https://example.org/v1"}
