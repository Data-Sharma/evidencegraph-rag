from pathlib import Path

from evidencegraph.embedding_index import build_embedding_index
from evidencegraph.embeddings import (
    EmbeddingConfig,
    EmbeddingMetadata,
    FakeEmbeddingEncoder,
)
from evidencegraph.storage import Store


def test_index_workflow_reuses_cache_and_reports_counts(tmp_path: Path):
    data_dir = tmp_path / "data"
    Store(data_dir).add_document("sample.md", "A short document for indexing.")
    cache_path = tmp_path / "embeddings.db"
    encoder = FakeEmbeddingEncoder(EmbeddingConfig(model_name="fake", expected_dimension=4))

    first = build_embedding_index(data_dir, cache_path, encoder)
    second = build_embedding_index(data_dir, cache_path, encoder)

    assert first.passage_count == 1
    assert first.cache_hits == 0
    assert first.cache_misses == 1
    assert second.passage_count == 1
    assert second.cache_hits == 1
    assert second.cache_misses == 0
    assert first.model_name == second.model_name == "fake"
    assert first.dimension == second.dimension == 4
    assert first.elapsed_seconds >= 0
    assert second.elapsed_seconds >= 0


def test_empty_corpus_reports_without_encoding(tmp_path: Path):
    class FailingEncoder(FakeEmbeddingEncoder):
        @property
        def metadata(self):
            raise AssertionError("empty corpus must not access encoder metadata")

    data_dir = tmp_path / "data"
    cache_path = tmp_path / "embeddings.db"
    encoder = FailingEncoder(EmbeddingConfig(model_name="fake", expected_dimension=4))

    report = build_embedding_index(
        data_dir,
        cache_path,
        encoder,
        EmbeddingMetadata("fake", 4, "cpu"),
    )

    assert report.passage_count == 0
    assert report.cache_hits == 0
    assert report.cache_misses == 0
    assert report.model_name == "fake"
    assert report.dimension == 4


def test_workflow_uses_store_chunking(tmp_path: Path):
    data_dir = tmp_path / "data"
    text = " ".join(["word"] * 901)
    Store(data_dir).add_document("long.md", text)
    encoder = FakeEmbeddingEncoder(EmbeddingConfig(model_name="fake", expected_dimension=2))

    report = build_embedding_index(
        data_dir,
        tmp_path / "embeddings.db",
        encoder,
        EmbeddingMetadata("fake", 2, "cpu"),
    )

    assert report.passage_count == 2
