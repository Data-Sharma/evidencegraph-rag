from pathlib import Path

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
    assert state == "sufficient"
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

