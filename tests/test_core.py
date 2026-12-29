from pathlib import Path

import pytest

from evidencegraph.graph import build_graph
from evidencegraph.models import Passage, QueryPlan, RetrievalResult
from evidencegraph.planning import make_plan
from evidencegraph.retrieval import Retriever, assess_evidence
from evidencegraph.service import EvidenceGraphService
from evidencegraph.storage import Store
from evidencegraph.text import chunk_text, normalize, tokenize


def test_text_and_chunk_invariants():
    assert normalize("  Hello\u00a0WORLD ") == "hello world"
    assert tokenize("ID-42, exact") == ["id-42", "exact"]
    chunks = chunk_text(" ".join(["word"] * 100), size=20, overlap=3)
    assert chunks and all(chunk for chunk in chunks)


def test_hybrid_retrieval_and_sufficiency(tmp_path: Path):
    store = Store(tmp_path)
    store.add_document("one.md", "The retention period is thirty days.")
    results = Retriever(store.passages()).search("What is the retention period?", 3)
    assert results and results[0].passage.document_name == "one.md"
    state, coverage = assess_evidence("retention period", results)
    assert state == "unassessed"
    assert coverage > 0


def test_planner_is_bounded():
    plan = make_plan("Compare version one and version two policies", top_k=100, max_rounds=99)
    assert plan.category == "comparison"
    assert plan.top_k == 20
    assert plan.max_rounds == 3
    assert plan.decompose


def test_document_lifecycle(tmp_path: Path):
    store = Store(tmp_path)
    document = store.add_document("a.txt", "alpha beta")
    assert len(store.documents()) == 1
    assert store.delete_document(document.id)
    assert store.passages() == []
    assert not store.delete_document(document.id)


def test_service_rejects_blank_question_and_abstains_without_evidence(tmp_path: Path):
    service = EvidenceGraphService(Store(tmp_path))

    with pytest.raises(ValueError, match="question cannot be empty"):
        service.ask("  ")

    question_id, answer = service.ask("What does the empty corpus say?")

    assert question_id
    assert answer.state.value == "unavailable"
    assert answer.citations == []
    assert service.store.get_graph(question_id) is not None


def test_service_expands_low_coverage_results_and_stops_without_new_passages(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    import evidencegraph.service as service_module

    first = Passage("p1", "d1", "one.md", "alpha backend", 0, "v1")
    second = Passage("p2", "d2", "two.md", "beta cache", 0, "v1")
    batches = [
        [RetrievalResult(first, 0.4, "bm25", 1)],
        [
            RetrievalResult(first, 0.4, "bm25", 1),
            RetrievalResult(second, 0.3, "dense", 1),
        ],
        [RetrievalResult(second, 0.3, "dense", 1)],
    ]

    class StubRetriever:
        def __init__(self, _passages):
            self.searches = 0

        def search(self, _query, _top_k, _methods):
            batch = batches[self.searches]
            self.searches += 1
            return batch

    plan = QueryPlan(
        category="comparison",
        methods=["bm25", "dense"],
        top_k=2,
        rerank=False,
        decompose=True,
        max_rounds=3,
        budget=4,
        subquestions=["Compare alpha backend", "beta cache"],
    )
    assessments = iter([("unassessed", 0.0), ("unassessed", 0.5)])
    monkeypatch.setattr(service_module, "make_plan", lambda *_args, **_kwargs: plan)
    monkeypatch.setattr(service_module, "Retriever", StubRetriever)
    monkeypatch.setattr(
        service_module,
        "assess_evidence",
        lambda *_args: next(assessments),
    )

    _question_id, answer = EvidenceGraphService(Store(tmp_path)).ask(
        "Compare alpha backend and beta cache"
    )

    assert answer.diagnostics["rounds"] == 2
    assert [citation["passage_id"] for citation in answer.citations] == ["p1", "p2"]
    assert [node.id for node in answer.graph.nodes if node.kind == "passage"] == [
        "passage:p1",
        "passage:p2",
    ]


def test_unrelated_retrieval_returns_no_zero_score_candidates():
    passage = Passage("p1", "d1", "one.md", "database indexing policy", 0, "v1")
    assert Retriever([passage]).search("completely unrelated astronomy", 5) == []


def test_retrieval_ties_are_stable_and_invalid_methods_fail():
    passages = [
        Passage("b", "d", "x.md", "alpha beta", 0, "v1"),
        Passage("a", "d", "x.md", "alpha beta", 1, "v1"),
    ]
    assert [r.passage.id for r in Retriever(passages).search("alpha", 2, ["bm25"])] == [
        "a",
        "b",
    ]
    with pytest.raises(ValueError, match="unknown retrieval methods"):
        Retriever(passages).search("alpha", methods=["learned"])


def test_generation_separates_supported_answer_from_evidence_assessment():
    passage = Passage("p1", "d1", "one.md", "The retention period is thirty days.", 0, "v1")
    result = RetrievalResult(passage, 1.0, "bm25", 1)
    state, _coverage = assess_evidence("What is the retention period?", [result])
    graph = build_graph("What is the retention period?", [result], state)
    from evidencegraph.generation import answer_question

    answer = answer_question("What is the retention period?", [result], state, graph, 1.0)
    assert answer.state.value == "unassessed"
    assert answer.answerability_assessment.value == "supported"
    assert answer.abstained is False
    assert answer.evidence_available is True
    assert answer.definitive_answer == "The retention period is thirty days."
    assert answer.claims[0]["verified"] is False
    assert answer.claims[0]["verification_status"] == "not_performed"


@pytest.mark.parametrize(
    ("state", "abstains"),
    [
        ("partial", False),
        ("sufficient", False),
        ("unassessed", False),
        ("conflicting", True),
        ("insufficient", True),
        ("unavailable", True),
    ],
)
def test_generation_applies_explicit_answerability_policy(state: str, abstains: bool):
    from evidencegraph.generation import answer_question

    passage = Passage("p1", "d1", "one.md", "Relevant excerpt.", 0, "v1")
    result = RetrievalResult(passage, 1.0, "bm25", 1)
    graph = build_graph("Question?", [result], state)

    answer = answer_question("Question?", [result], state, graph, 0.5)

    assert answer.abstained is True
    assert answer.answerability_assessment.value == "insufficient"
    assert answer.evidence_available is True
    assert "insufficient support" in answer.text or "requirements" in answer.text
    assert all(claim["verified"] is False for claim in answer.claims)


def test_evidence_graph_has_document_to_passage_relationship_and_deduplicates():
    passage = Passage("p1", "d1", "one.md", "text", 0, "v1")
    results = [
        RetrievalResult(passage, 0.4, "bm25", 1),
        RetrievalResult(passage, 0.7, "dense", 2),
    ]
    graph = build_graph("question", results, "unassessed")
    ids = [node.id for node in graph.nodes]
    assert len(ids) == len(set(ids))
    assert (
        graph.edges.count(next(edge for edge in graph.edges if edge.relation == "HAS_PASSAGE")) == 1
    )
    assert any(edge.source == "document:d1" and edge.target == "passage:p1" for edge in graph.edges)
