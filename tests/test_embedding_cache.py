import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from evidencegraph.embeddings import (
    EmbeddingCache,
    EmbeddingCacheIdentity,
    EmbeddingMetadata,
)


def identity(
    text: str = "passage text",
    model: str = "model-a",
    revision: str | None = "rev-a",
    dimension: int = 3,
    normalization: str = "v1",
    device: str = "cpu",
    encoder_settings: str = "default",
) -> EmbeddingCacheIdentity:
    return EmbeddingCacheIdentity.from_text(
        "passage-1",
        text,
        EmbeddingMetadata(
            model,
            dimension,
            device,
            revision,
            encoder_settings=encoder_settings,
        ),
        normalization,
    )


def test_cache_miss_hit_round_trip_and_reopen(tmp_path: Path):
    database = tmp_path / "embeddings.db"
    cache = EmbeddingCache(database)
    key = identity()
    assert cache.get(key) is None
    cache.put(key, (0.1, 0.2, 0.3))
    assert cache.get(key) == pytest.approx((0.1, 0.2, 0.3))
    assert EmbeddingCache(database).get(key) == pytest.approx((0.1, 0.2, 0.3))


@pytest.mark.parametrize(
    "changed",
    [
        {"text": "changed passage"},
        {"model": "model-b"},
        {"revision": "rev-b"},
        {"dimension": 4},
        {"normalization": "v2"},
        {"device": "cuda"},
        {"encoder_settings": "batch-size=16"},
    ],
)
def test_identity_changes_cause_cache_miss(tmp_path: Path, changed: dict):
    cache = EmbeddingCache(tmp_path / "embeddings.db")
    cache.put(identity(), (0.1, 0.2, 0.3))
    changed_identity = identity(**changed)
    assert cache.get(changed_identity) is None


def test_invalid_vectors_are_rejected_on_write(tmp_path: Path):
    cache = EmbeddingCache(tmp_path / "embeddings.db")
    with pytest.raises(ValueError, match="dimension"):
        cache.put(identity(), (1.0, 2.0))
    with pytest.raises(ValueError, match="non-finite"):
        cache.put(identity(), (1.0, float("nan"), 2.0))


def test_corrupt_vectors_fail_as_cache_misses(tmp_path: Path):
    database = tmp_path / "embeddings.db"
    cache = EmbeddingCache(database)
    key = identity()
    cache.put(key, (0.1, 0.2, 0.3))
    with closing(sqlite3.connect(database)) as db, db:
        db.execute(
            "UPDATE embedding_cache SET vector_json = ? WHERE cache_key = ?",
            (json.dumps([0.1, "bad", 0.3]), key.cache_key),
        )
    assert cache.get(key) is None
    with closing(sqlite3.connect(database)) as db, db:
        assert (
            db.execute(
                "SELECT COUNT(*) FROM embedding_cache WHERE cache_key = ?",
                (key.cache_key,),
            ).fetchone()[0]
            == 0
        )


def test_invalidate_passage_and_clear(tmp_path: Path):
    cache = EmbeddingCache(tmp_path / "embeddings.db")
    first = identity()
    second = EmbeddingCacheIdentity.from_text(
        "passage-2",
        "other passage",
        EmbeddingMetadata("model-a", 3, "cpu", "rev-a"),
    )
    cache.put(first, (0.1, 0.2, 0.3))
    cache.put(second, (0.3, 0.2, 0.1))
    cache.invalidate_passage("passage-1")
    assert cache.get(first) is None
    assert cache.get(second) == pytest.approx((0.3, 0.2, 0.1))
    cache.clear()
    assert cache.get(second) is None


def test_empty_serialized_vector_fails_safely(tmp_path: Path):
    database = tmp_path / "embeddings.db"
    cache = EmbeddingCache(database)
    key = identity()
    cache.put(key, (0.1, 0.2, 0.3))
    with closing(sqlite3.connect(database)) as db, db:
        db.execute(
            "UPDATE embedding_cache SET vector_json = ? WHERE cache_key = ?",
            ("[]", key.cache_key),
        )
    assert cache.get(key) is None


def test_in_memory_cache_is_rejected_explicitly():
    with pytest.raises(ValueError, match="':memory:' is unsupported"):
        EmbeddingCache(Path(":memory:"))
