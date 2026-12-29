from pathlib import Path

import pytest

from evidencegraph.graph import build_graph
from evidencegraph.models import Passage, RetrievalResult
from evidencegraph.planning import make_plan
from evidencegraph.retrieval import Retriever, assess_evidence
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


def test_assessment_is_unassessed_and_generation_never_claims_verified():
    passage = Passage("p1", "d1", "one.md", "The retention period is thirty days.", 0, "v1")
    result = RetrievalResult(passage, 1.0, "bm25", 1)
    state, _coverage = assess_evidence("What is the retention period?", [result])
    graph = build_graph("What is the retention period?", [result], state)
    from evidencegraph.generation import answer_question

    answer = answer_question("What is the retention period?", [result], state, graph, 1.0)
    assert answer.state.value == "unassessed"
    assert answer.claims[0]["verified"] is False
    assert answer.claims[0]["verification_status"] == "unassessed"
    assert "not verified" in answer.text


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
