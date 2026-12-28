from __future__ import annotations

from dataclasses import dataclass

from ..models import Passage
from .cache import EmbeddingCache, EmbeddingCacheIdentity
from .protocol import EmbeddingEncoder, EmbeddingMetadata, Vector
from .vectors import validate_vector


@dataclass(frozen=True)
class PreparedEmbedding:
    passage_id: str
    vector: Vector


@dataclass(frozen=True)
class EmbeddingPreparationResult:
    embeddings: tuple[PreparedEmbedding, ...]
    metadata: EmbeddingMetadata | None
    cache_hits: int
    cache_misses: int


class PassageEmbeddingPreparer:
    def __init__(self, encoder: EmbeddingEncoder, cache: EmbeddingCache):
        self.encoder = encoder
        self.cache = cache

    def prepare(self, passages: list[Passage]) -> EmbeddingPreparationResult:
        if not passages:
            return EmbeddingPreparationResult((), None, 0, 0)

        metadata = self.encoder.metadata
        identities = [
            EmbeddingCacheIdentity.from_text(passage.id, passage.text, metadata)
            for passage in passages
        ]
        ordered_vectors: list[Vector | None] = [None] * len(passages)
        missing_indices: list[int] = []
        for index, identity in enumerate(identities):
            cached = self.cache.get(identity)
            if cached is None:
                missing_indices.append(index)
            else:
                ordered_vectors[index] = cached

        if missing_indices:
            texts = [passages[index].text for index in missing_indices]
            batch = self.encoder.encode_documents(texts)
            if batch.metadata != metadata:
                raise ValueError("encoder metadata changed during document encoding")
            if len(batch.vectors) != len(missing_indices):
                raise ValueError(
                    f"encoder returned {len(batch.vectors)} vectors for {len(missing_indices)} passages"
                )
            encoded = [
                validate_vector(vector, metadata.dimension)
                for vector in batch.vectors
            ]
            for index, vector in zip(missing_indices, encoded):
                ordered_vectors[index] = vector
            for index, vector in zip(missing_indices, encoded):
                self.cache.put(identities[index], vector)

        if any(vector is None for vector in ordered_vectors):
            raise RuntimeError("embedding preparation produced an incomplete result")
        return EmbeddingPreparationResult(
            embeddings=tuple(
                PreparedEmbedding(passage.id, vector)
                for passage, vector in zip(passages, ordered_vectors)
                if vector is not None
            ),
            metadata=metadata,
            cache_hits=len(passages) - len(missing_indices),
            cache_misses=len(missing_indices),
        )
