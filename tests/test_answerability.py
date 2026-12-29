from evidencegraph.answerability import OfflineAnswerabilityVerifier
from evidencegraph.generation import UNASSESSED_MESSAGE, answer_question
from evidencegraph.graph import build_graph
from evidencegraph.models import (
    AnswerabilityState,
    Passage,
    RetrievalResult,
)


def result(passage_id: str, text: str, rank: int = 1) -> RetrievalResult:
    passage = Passage(passage_id, "doc", "facts.md", text, rank - 1, "v1")
    return RetrievalResult(passage, 1.0 / rank, "bm25", rank)


def test_verifier_requires_question_specific_terms_and_numeric_details():
    verifier = OfflineAnswerabilityVerifier()

    supported = verifier.assess(
        "What timeout is configured for API retries?",
        [result("p1", "API retries are configured with a timeout of 30 seconds.")],
    )
    insufficient = verifier.assess(
        "What database timeout is configured?",
        [result("p1", "API retries are configured with a timeout of 30 seconds.")],
    )

    assert supported.state is AnswerabilityState.SUPPORTED
    assert "30 seconds" in (supported.answer_text or "")
    assert insufficient.state is AnswerabilityState.INSUFFICIENT
    assert any("database" in fact for fact in insufficient.missing_facts)


def test_verifier_detects_conflicting_polarity_for_yes_no_question():
    assessment = OfflineAnswerabilityVerifier().assess(
        "Does the API support encryption?",
        [
            result("negative", "The API does not support encryption."),
            result("positive", "The API supports encryption.", rank=2),
        ],
    )

    assert assessment.state is AnswerabilityState.CONTRADICTORY
    assert set(assessment.supporting_passage_ids) == {"negative", "positive"}


def test_abstention_preserves_retrieved_evidence_and_unassessed_message():
    retrieved = [result("p1", "A related API document describes retry behavior.")]
    graph = build_graph("What is it?", retrieved, "unassessed")
    answer = answer_question("What is it?", retrieved, "unassessed", graph, 0.4)

    assert answer.abstained is True
    assert answer.evidence_available is True
    assert answer.retrieved_passage_ids == ["p1"]
    assert answer.evidence_text == retrieved[0].passage.text
    assert answer.text == UNASSESSED_MESSAGE
    assert answer.citations[0]["passage_id"] == "p1"
    assert answer.graph.nodes


def test_no_retrieved_evidence_abstains_without_claims():
    graph = build_graph("What is the timeout?", [], "unavailable")
    answer = answer_question("What is the timeout?", [], "unavailable", graph, 0.0)

    assert answer.abstained is True
    assert answer.evidence_available is False
    assert answer.claims == []
    assert answer.definitive_answer is None
