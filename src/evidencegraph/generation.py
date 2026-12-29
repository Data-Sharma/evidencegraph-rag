from __future__ import annotations

from .answerability import AnswerabilityAssessment, OfflineAnswerabilityVerifier
from .models import (
    Answer,
    AnswerabilityState,
    AnswerGenerationState,
    EvidenceGraph,
    EvidenceState,
    FactualVerificationState,
    RetrievalResult,
)

UNASSESSED_MESSAGE = (
    "Potentially relevant evidence was retrieved, but there is insufficient verified support "
    "to provide a definitive answer."
)


def answer_question(
    question: str,
    results: list[RetrievalResult],
    state: str,
    graph: EvidenceGraph,
    confidence: float,
    assessment: AnswerabilityAssessment | None = None,
) -> Answer:
    evidence_state = EvidenceState(state)
    if assessment is None:
        assessment = OfflineAnswerabilityVerifier().assess(question, results)
    citations = [
        {
            "passage_id": result.passage.id,
            "document": result.passage.document_name,
            "version": result.passage.version,
            "excerpt": result.passage.text[:240],
        }
        for result in results[:4]
    ]
    evidence_text = " ".join(result.passage.text for result in results[:3])
    abstained = assessment.state is not AnswerabilityState.SUPPORTED
    definitive_answer = assessment.answer_text if not abstained else None
    if assessment.state is AnswerabilityState.UNASSESSED:
        text = UNASSESSED_MESSAGE
    elif assessment.state is AnswerabilityState.CONTRADICTORY:
        text = "Retrieved evidence is contradictory, so I cannot provide a definitive answer."
    elif assessment.state is AnswerabilityState.INSUFFICIENT:
        if not results:
            text = "No evidence was retrieved, so there is insufficient support to provide a definitive answer."
        else:
            text = "Retrieved evidence does not satisfy the question-specific requirements, so I cannot provide a definitive answer."
    elif definitive_answer is not None:
        text = definitive_answer
    else:
        text = UNASSESSED_MESSAGE
        abstained = True
        definitive_answer = None

    if abstained or definitive_answer is None:
        claims: list[dict] = []
    else:
        claims = [
            {
                "text": definitive_answer,
                "supporting_passage_ids": list(assessment.supporting_passage_ids),
                "verified": False,
                "verification_status": FactualVerificationState.NOT_PERFORMED.value,
            }
        ]
    return Answer(
        text=text,
        state=evidence_state,
        citations=citations,
        claims=claims,
        graph=graph,
        evidence_available=bool(results),
        retrieved_passage_ids=[result.passage.id for result in results],
        evidence_text=evidence_text,
        answerability_assessment=assessment.state,
        abstained=abstained,
        definitive_answer=definitive_answer,
        answer_generation=(
            AnswerGenerationState.EXTRACTIVE
            if definitive_answer is not None
            else AnswerGenerationState.NOT_GENERATED
        ),
        factual_verification=FactualVerificationState.NOT_PERFORMED,
        diagnostics={
            "evidence_coverage": confidence,
            "citation_count": len(citations),
            "answerability": assessment.as_dict(),
        },
    )
