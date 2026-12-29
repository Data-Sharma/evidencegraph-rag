from pathlib import Path

import pytest

from evidencegraph.embeddings import (
    EmbeddingBatch,
    EmbeddingCache,
    EmbeddingConfig,
    FakeEmbeddingEncoder,
    PassageEmbeddingPreparer,
)
from evidencegraph.models import Passage


def passages(*texts: str) -> list[Passage]:
    return [
        Passage(f"p{index}", "doc", "doc.md", text, index, "test")
        for index, text in enumerate(texts)
    ]


class CountingEncoder(FakeEmbeddingEncoder):
    def __init__(self, config: EmbeddingConfig):
        super().__init__(config)
        self.document_calls: list[tuple[str, ...]] = []
        self.fail = False

    def encode_documents(self, texts):
        self.document_calls.append(tuple(texts))
        if self.fail:
            raise RuntimeError("encoder failed")
        return super().encode_documents(texts)


def preparer(
    tmp_path: Path, revision: str = "r1"
) -> tuple[PassageEmbeddingPreparer, CountingEncoder]:
    config = EmbeddingConfig(model_name="fake", revision=revision, expected_dimension=4)
    encoder = CountingEncoder(config)
    return PassageEmbeddingPreparer(encoder, EmbeddingCache(tmp_path / "embeddings.db")), encoder


def test_first_preparation_populates_cache_and_second_hits(tmp_path: Path):
    service, encoder = preparer(tmp_path)
    source = passages("one", "two")
    first = service.prepare(source)
    second = service.prepare(source)
    assert first.cache_hits == 0
    assert first.cache_misses == 2
    assert second.cache_hits == 2
    assert second.cache_misses == 0
    assert len(encoder.document_calls) == 1
    assert [item.passage_id for item in second.embeddings] == ["p0", "p1"]
    reversed_result = service.prepare(list(reversed(source)))
    assert [item.passage_id for item in reversed_result.embeddings] == ["p1", "p0"]


def test_new_and_changed_passages_only_encode_misses(tmp_path: Path):
    service, encoder = preparer(tmp_path)
    service.prepare(passages("one", "two"))
    result = service.prepare(passages("one", "changed", "three"))
    assert result.cache_hits == 1
    assert result.cache_misses == 2
    assert encoder.document_calls[-1] == ("changed", "three")


def test_revision_change_misses_all_passages(tmp_path: Path):
    first, _encoder = preparer(tmp_path, "r1")
    source = passages("one")
    first.prepare(source)
    second, second_encoder = preparer(tmp_path, "r2")
    result = second.prepare(source)
    assert result.cache_hits == 0
    assert result.cache_misses == 1
    assert second_encoder.document_calls == [("one",)]


def test_empty_input_does_not_call_encoder(tmp_path: Path):
    service, encoder = preparer(tmp_path)
    result = service.prepare([])
    assert result == service.prepare([])
    assert result.metadata is None
    assert encoder.document_calls == []


def test_encoder_failure_does_not_write_cache(tmp_path: Path):
    service, encoder = preparer(tmp_path)
    encoder.fail = True
    with pytest.raises(RuntimeError, match="encoder failed"):
        service.prepare(passages("one", "two"))
    encoder.fail = False
    result = service.prepare(passages("one", "two"))
    assert result.cache_hits == 0
    assert result.cache_misses == 2
    assert len(encoder.document_calls) == 2


def test_invalid_batch_is_not_cached_and_dimensions_are_consistent(tmp_path: Path):
    class InvalidEncoder(CountingEncoder):
        def encode_documents(self, texts):
            self.document_calls.append(tuple(texts))
            return EmbeddingBatch(
                ((1.0, 2.0),) * len(texts),
                self.metadata,
            )

    config = EmbeddingConfig(model_name="fake", expected_dimension=4)
    encoder = InvalidEncoder(config)
    service = PassageEmbeddingPreparer(encoder, EmbeddingCache(tmp_path / "embeddings.db"))
    with pytest.raises(ValueError, match="dimension"):
        service.prepare(passages("one"))
