"""Specialist agents used by the LangGraph research workflow."""

import re

from research_lab.models import (
    EvidenceItem,
    ResearchClaim,
    ResearchRequest,
    SourceRecord,
)
from research_lab.providers import TextProvider
from research_lab.retrieval import extract_evidence
from research_lab.sources import OpenAlexSource, demo_sources, documents_to_sources


class ResearchPlannerAgent:
    """Translate a broad question into a small, auditable research plan."""

    def run(self, question: str) -> list[str]:
        return [
            f"Define the scope and key concepts in: {question}",
            "Conduct source discovery by identifying relevant scholarly literature and available source documents.",
            "Retrieve passages that directly address the research question.",
            "Review source traceability, evidence gaps and interpretation risks.",
            "Synthesize a concise, qualified answer with auditable source markers.",
        ]


class DiscoveryAgent:
    """Coordinate scholarly discovery and local-document ingestion."""

    def run(
        self,
        request: ResearchRequest,
        source_client: OpenAlexSource,
    ) -> list[SourceRecord]:
        local_sources = documents_to_sources(request.documents)
        if request.mode == "demo":
            return local_sources or demo_sources()
        scholarly_sources = source_client.search(request.question, request.max_sources)
        combined = scholarly_sources + local_sources
        if not combined:
            raise RuntimeError(
                "No source records were returned. Try a broader question or add local documents."
            )
        return combined


class EvidenceRetrievalAgent:
    """Rank and extract passages while retaining their source identifiers."""

    def run(
        self,
        question: str,
        sources: list[SourceRecord],
    ) -> list[EvidenceItem]:
        return extract_evidence(question, sources, max_items=12)


class CriticalReviewAgent:
    """Check whether extracted statements remain traceable to retrieved records."""

    def run(
        self,
        evidence: list[EvidenceItem],
        sources: list[SourceRecord],
        enabled: bool = True,
    ) -> tuple[list[ResearchClaim], list[str]]:
        if not enabled:
            return [], ["Critical review was disabled for this run."]
        if all(source.source_type == "demo" for source in sources):
            return [], [
                "The demonstration corpus is synthetic and cannot support substantive research claims."
            ]
        claims = [
            ResearchClaim(
                claim_id=f"CLM-{index:03d}",
                text=item.excerpt,
                evidence_ids=[item.evidence_id],
                traceability_status="traceable",
                reviewer_note=(
                    "Passage is linked to a retrieved source record. A human reviewer must "
                    "assess context, study quality and whether the passage supports an interpretation."
                ),
            )
            for index, item in enumerate(evidence, start=1)
        ]
        limitations = [
            "Traceability confirms a source link, not the truth or methodological quality of a claim.",
            "Automated lexical retrieval may miss relevant sources or rank contextually irrelevant passages.",
        ]
        return claims, limitations


class SynthesisAgent:
    """Produce a concise synthesis without inventing evidence."""

    def run(
        self,
        question: str,
        sources: list[SourceRecord],
        evidence: list[EvidenceItem],
        provider: TextProvider,
    ) -> tuple[str, list[str]]:
        if sources and all(source.source_type == "demo" for source in sources):
            return (
                "This run used the synthetic demonstration corpus. It illustrates agent "
                "coordination, retrieval and traceability only; it does not establish findings "
                "about the submitted research question and its records must not be cited.",
                [],
            )

        source_positions = {source.source_id: index for index, source in enumerate(sources, start=1)}
        findings = [
            f"{item.excerpt} [S{source_positions[item.source_id]}]"
            for item in evidence
            if item.source_id in source_positions
        ][:6]

        if not evidence:
            return (
                "The discovery step returned source metadata, but no usable abstract or document "
                "passages were available for evidence extraction. No substantive synthesis is "
                "provided. Inspect the source register or supply documents with readable text.",
                [],
            )

        if provider.provider_name == "openai":
            evidence_block = "\n".join(findings)
            prompt = (
                f"Research question: {question}\n\n"
                f"Retrieved evidence excerpts:\n{evidence_block}\n\n"
                "Write one cautious paragraph (120 words maximum). Use only these excerpts, "
                "retain the [S#] markers, state that relevance ranking is not quality appraisal, "
                "and identify where the evidence is insufficient."
            )
            generated = provider.generate(prompt).strip()
            if generated:
                return generated, findings

        scholarly_count = sum(source.source_type == "scholarly" for source in sources)
        local_count = sum(source.source_type == "local_document" for source in sources)
        summary = (
            f"The workflow retrieved {len(sources)} source record(s), including "
            f"{scholarly_count} scholarly metadata record(s) and {local_count} local document(s), "
            f"and selected {len(evidence)} relevant passage(s). The excerpts below are a "
            "traceable evidence map rather than a formal quality appraisal or proof of causation. "
            "Interpret each passage in the context of its full source."
        )
        return summary, findings


class CitationAuditAgent:
    """Check source-marker integrity and classify provenance limitations."""

    marker_pattern = re.compile(r"\[S(\d+)\]")

    def run(
        self,
        summary: str,
        findings: list[str],
        sources: list[SourceRecord],
    ) -> dict:
        text = " ".join([summary, *findings])
        referenced = sorted({int(value) for value in self.marker_pattern.findall(text)})
        valid = [number for number in referenced if 1 <= number <= len(sources)]
        invalid = [number for number in referenced if number < 1 or number > len(sources)]
        scholarly = sum(source.source_type == "scholarly" for source in sources)
        local = sum(source.source_type == "local_document" for source in sources)
        demo = sum(source.source_type == "demo" for source in sources)
        return {
            "source_markers_found": len(referenced),
            "valid_source_markers": valid,
            "invalid_source_markers": invalid,
            "marker_integrity": "passed" if not invalid else "failed",
            "scholarly_records": scholarly,
            "local_documents": local,
            "synthetic_demo_records": demo,
            "external_citation_available": scholarly > 0,
            "warning": (
                "Marker validation does not prove that a source supports a claim."
                if scholarly or local
                else "Synthetic demonstration records are not real publications and must not be cited."
            ),
        }
