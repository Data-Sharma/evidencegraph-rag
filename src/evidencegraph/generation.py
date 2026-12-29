from __future__ import annotations

from .models import Answer, EvidenceGraph, EvidenceState, RetrievalResult


def answer_question(
    question: str,
    results: list[RetrievalResult],
    state: str,
    graph: EvidenceGraph,
    confidence: float,
) -> Answer:
    evidence_state = EvidenceState(state)
    citations = [
        {
            "passage_id": result.passage.id,
            "document": result.passage.document_name,
            "version": result.passage.version,
            "excerpt": result.passage.text[:240],
        }
        for result in results[:4]
    ]
    if evidence_state in {
        EvidenceState.INSUFFICIENT,
        EvidenceState.UNAVAILABLE,
        EvidenceState.CONFLICTING,
    }:
        text = "I cannot answer reliably from the indexed documents. The available evidence is insufficient."
        claims: list[dict] = []
    else:
        selected = results[:3]
        excerpts = " ".join(result.passage.text for result in selected)
        text = f"Potentially relevant evidence (not verified): {excerpts}"
        claims = [
            {
                "text": text,
                "supporting_passage_ids": [result.passage.id for result in selected],
                "verified": False,
                "verification_status": "unassessed",
            }
        ]
    return Answer(
        text=text,
        state=evidence_state,
        citations=citations,
        claims=claims,
        graph=graph,
        diagnostics={"evidence_coverage": confidence, "citation_count": len(citations)},
    )
