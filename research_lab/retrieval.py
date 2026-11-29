"""Lexical retrieval and evidence passage ranking."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from research_lab.models import EvidenceItem, SourceRecord


def _score_texts(query: str, texts: list[str]) -> list[float]:
    if not texts:
        return []
    usable = [text if text.strip() else " " for text in texts]
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
        matrix = vectorizer.fit_transform([query, *usable])
        scores = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
        return [float(score) for score in scores]
    except ValueError:
        return [0.0 for _ in texts]


def rank_sources(query: str, sources: list[SourceRecord]) -> list[tuple[SourceRecord, float]]:
    """Rank source records by lexical relevance to the research question."""
    texts = [f"{source.title}. {source.abstract}" for source in sources]
    scores = _score_texts(query, texts)
    ranked = sorted(zip(sources, scores, strict=True), key=lambda item: item[1], reverse=True)
    return ranked


def extract_evidence(
    query: str,
    sources: list[SourceRecord],
    max_items: int = 12,
) -> list[EvidenceItem]:
    """Select the most relevant sentence-level passages and preserve source links."""
    candidates: list[tuple[SourceRecord, str]] = []
    for source in sources:
        for sentence in source.abstract.replace("\n", " ").split(". "):
            excerpt = sentence.strip()
            if len(excerpt) >= 35:
                candidates.append((source, excerpt.rstrip(".") + "."))
    if not candidates:
        return []

    scores = _score_texts(query, [excerpt for _, excerpt in candidates])
    ranked = sorted(
        zip(candidates, scores, strict=True),
        key=lambda item: item[1],
        reverse=True,
    )
    evidence: list[EvidenceItem] = []
    seen: set[tuple[str, str]] = set()
    for (source, excerpt), score in ranked:
        key = (source.source_id, excerpt)
        if key in seen:
            continue
        seen.add(key)
        evidence.append(
            EvidenceItem(
                evidence_id=f"EV-{len(evidence) + 1:03d}",
                source_id=source.source_id,
                excerpt=excerpt[:1200],
                relevance_score=max(0.0, min(1.0, score)),
            )
        )
        if len(evidence) >= max_items:
            break
    return evidence
