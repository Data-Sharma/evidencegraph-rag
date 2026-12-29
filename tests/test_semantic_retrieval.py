import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from evidencegraph.embeddings import EmbeddingCache, EmbeddingConfig, FakeEmbeddingEncoder
from evidencegraph.models import Passage
from evidencegraph.semantic_retrieval import SemanticRetriever


def passages(*ids: str) -> list[Passage]:
    return [
        Passage(identifier, "doc", "doc.md", identifier, index, "test")
        for index, identifier in enumerate(ids)
    ]


def retriever(
    tmp_path: Path,
    document_vectors: dict[str, tuple[float, ...]],
    query_vectors: dict[str, tuple[float, ...]],
    source: list[Passage] | None = None,
) -> SemanticRetriever:
    source = source or passages(*document_vectors)
    encoder = FakeEmbeddingEncoder(
        EmbeddingConfig(model_name="fake", expected_dimension=2),
        document_vectors=document_vectors,
        query_vectors=query_vectors,
    )
    return SemanticRetriever(source, encoder, EmbeddingCache(tmp_path / "embeddings.db"))


def test_semantic_ranking_encodes_query_and_maps_passages(tmp_path: Path):
    service = retriever(
        tmp_path,
        {"p1": (1, 0), "p2": (0, 1), "p3": (-1, 0)},
        {"query": (1, 0)},
    )

    results = service.search("query", top_k=3)

    assert [result.passage.id for result in results] == ["p1", "p2", "p3"]
    assert [result.method for result in results] == ["semantic"] * 3
    assert [result.rank for result in results] == [1, 2, 3]
    assert results[0].score == pytest.approx(1.0)
    assert results[1].score == pytest.approx(0.0)
    assert results[2].score == pytest.approx(-1.0)


def test_ties_are_sorted_by_passage_id_and_top_k_is_applied(tmp_path: Path):
    service = retriever(
        tmp_path,
        {"z": (1, 0), "a": (1, 0), "m": (0, 1)},
        {"query": (1, 0)},
    )

    results = service.search("query", top_k=2)

    assert [result.passage.id for result in results] == ["a", "z"]


def test_empty_corpus_does_not_encode_query(tmp_path: Path):
    class FailingEncoder(FakeEmbeddingEncoder):
        def encode_query(self, query):
            raise AssertionError("empty corpus must not encode a query")

    encoder = FailingEncoder(EmbeddingConfig(model_name="fake", expected_dimension=2))
    service = SemanticRetriever([], encoder, EmbeddingCache(tmp_path / "embeddings.db"))

    assert service.search("query") == []


def test_invalid_query_dimensions_and_non_finite_values_are_rejected(tmp_path: Path):
    class InvalidEncoder(FakeEmbeddingEncoder):
        def encode_query(self, query):
            return (1.0, 2.0, 3.0)

    encoder = InvalidEncoder(EmbeddingConfig(model_name="fake", expected_dimension=2))
    service = SemanticRetriever(
        passages("p1"),
        encoder,
        EmbeddingCache(tmp_path / "embeddings.db"),
    )
    with pytest.raises(ValueError, match="dimension"):
        service.search("query")

    class NonFiniteEncoder(FakeEmbeddingEncoder):
        def encode_query(self, query):
            return (float("nan"), 0.0)

    encoder = NonFiniteEncoder(EmbeddingConfig(model_name="fake", expected_dimension=2))
    service = SemanticRetriever(
        passages("p1"),
        encoder,
        EmbeddingCache(tmp_path / "non-finite.db"),
    )
    with pytest.raises(ValueError, match="non-finite"):
        service.search("query")


def test_invalid_cached_vector_is_a_cache_miss_and_is_replaced(tmp_path: Path):
    cache_path = tmp_path / "embeddings.db"
    service = retriever(tmp_path, {"p1": (1, 0)}, {"query": (1, 0)})
    with closing(sqlite3.connect(cache_path)) as db, db:
        db.execute(
            "UPDATE embedding_cache SET vector_json = ?",
            (json.dumps([1.0]),),
        )

    results = service.search("query")

    assert [result.passage.id for result in results] == ["p1"]
    with closing(sqlite3.connect(cache_path)) as db, db:
        assert db.execute("SELECT COUNT(*) FROM embedding_cache").fetchone()[0] == 1


def test_duplicate_passage_ids_are_rejected(tmp_path: Path):
    duplicate = passages("p1", "p1")
    encoder = FakeEmbeddingEncoder(EmbeddingConfig(model_name="fake", expected_dimension=2))
    with pytest.raises(ValueError, match="duplicate passage ID"):
        SemanticRetriever(duplicate, encoder, EmbeddingCache(tmp_path / "embeddings.db"))
