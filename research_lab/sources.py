"""Scholarly discovery and transparent local/demo source adapters."""

import os
import re
from datetime import datetime, timezone
from typing import Any

import httpx

from research_lab.models import LocalDocument, SourceRecord


def reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    """Rebuild an OpenAlex abstract from its word-to-position representation."""
    if not inverted_index:
        return ""
    positioned: dict[int, str] = {}
    for word, positions in inverted_index.items():
        for position in positions:
            positioned[int(position)] = word
    return " ".join(positioned[index] for index in sorted(positioned))


class OpenAlexSource:
    """Search OpenAlex works metadata without requiring a paid API key."""

    endpoint = "https://api.openalex.org/works"

    def __init__(self, timeout: float | None = None) -> None:
        self.timeout = timeout or float(os.getenv("OPENALEX_TIMEOUT_SECONDS", "15"))

    def search(self, question: str, limit: int = 8) -> list[SourceRecord]:
        params = {
            "search": question,
            "per-page": limit,
            "select": "id,doi,title,publication_year,authorships,abstract_inverted_index,primary_location",
        }
        headers = {"User-Agent": "AutonomousResearchLab/1.0 (research discovery demonstrator)"}
        with httpx.Client(timeout=self.timeout, headers=headers) as client:
            response = client.get(self.endpoint, params=params)
            response.raise_for_status()
            payload = response.json()

        records: list[SourceRecord] = []
        for index, item in enumerate(payload.get("results", []), start=1):
            title = (item.get("title") or "").strip()
            if not title:
                continue
            authors = []
            for authorship in item.get("authorships", []):
                author = authorship.get("author") or {}
                name = author.get("display_name")
                if name:
                    authors.append(name)
            doi = item.get("doi")
            if doi:
                doi = re.sub(r"^https?://doi\.org/", "", doi, flags=re.IGNORECASE)
            location = item.get("primary_location") or {}
            landing_page = location.get("landing_page_url")
            url = f"https://doi.org/{doi}" if doi else landing_page or item.get("id")
            records.append(
                SourceRecord(
                    source_id=f"OA-{index:03d}",
                    title=title,
                    authors=authors[:12],
                    year=item.get("publication_year"),
                    doi=doi,
                    url=url,
                    abstract=reconstruct_abstract(item.get("abstract_inverted_index")),
                    provider="OpenAlex",
                    source_type="scholarly",
                    retrieved_at=datetime.now(timezone.utc),
                    is_demo=False,
                )
            )
        return records


def documents_to_sources(documents: list[LocalDocument]) -> list[SourceRecord]:
    """Convert extracted user documents into traceable local source records."""
    return [
        SourceRecord(
            source_id=f"DOC-{index:02d}",
            title=document.name,
            abstract=document.content,
            provider="User-uploaded document",
            source_type="local_document",
            retrieved_at=datetime.now(timezone.utc),
            is_demo=False,
        )
        for index, document in enumerate(documents, start=1)
    ]


def demo_sources() -> list[SourceRecord]:
    """Return synthetic workflow examples, never represented as real publications."""
    examples = [
        (
            "Synthetic demonstration record: research workflow design",
            "A transparent research workflow separates question planning, source discovery, "
            "screening, evidence extraction, synthesis and review. This synthetic example "
            "illustrates why each stage should retain a traceable record of its decisions.",
        ),
        (
            "Synthetic demonstration record: evidence traceability",
            "Evidence traceability links each extracted passage to the document from which it "
            "was obtained. A citation audit can check whether a source marker resolves to a "
            "known record, but it cannot prove that the source supports the interpretation.",
        ),
        (
            "Synthetic demonstration record: critical appraisal",
            "Critical appraisal considers study design, context, limitations, relevance and "
            "potential bias. Automated relevance ranking is useful for triage but is not a "
            "substitute for a formal quality appraisal by a qualified reviewer.",
        ),
        (
            "Synthetic demonstration record: responsible synthesis",
            "A responsible synthesis distinguishes source findings from interpretation, "
            "records uncertainty and identifies evidence gaps. Demonstration data should be "
            "labelled clearly and must not be cited as genuine research.",
        ),
    ]
    return [
        SourceRecord(
            source_id=f"DEMO-{index:02d}",
            title=title,
            abstract=abstract,
            provider="Synthetic demonstration corpus",
            source_type="demo",
            retrieved_at=datetime.now(timezone.utc),
            is_demo=True,
        )
        for index, (title, abstract) in enumerate(examples, start=1)
    ]


def source_summary(source: SourceRecord) -> dict[str, Any]:
    """Small display-safe metadata projection."""
    return {
        "source_id": source.source_id,
        "title": source.title,
        "year": source.year,
        "provider": source.provider,
        "source_type": source.source_type,
        "doi": source.doi,
        "url": source.url,
    }
