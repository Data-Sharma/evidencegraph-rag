from __future__ import annotations

from collections.abc import Sequence

from .embeddings import (
    EmbeddingCache,
    EmbeddingEncoder,
    EmbeddingPreparationResult,
    PassageEmbeddingPreparer,
    cosine_similarity,
    validate_vector,
)
from .models import Passage, RetrievalResult


class SemanticRetriever:
    """Opt-in cosine-similarity retrieval over prepared passage embeddings."""

    def __init__(
        self,
        passages: Sequence[Passage],
        encoder: EmbeddingEncoder,
        cache: EmbeddingCache,
    ) -> None:
        self.passages = tuple(passages)
        self._passage_by_id: dict[str, Passage] = {}
        for passage in self.passages:
            if passage.id in self._passage_by_id:
                raise ValueError(f"duplicate passage ID: {passage.id}")
            self._passage_by_id[passage.id] = passage
        self._preparer = PassageEmbeddingPreparer(encoder, cache)

    def prepare(self) -> EmbeddingPreparationResult:
        return self._preparer.prepare(list(self.passages))

    def search(self, query: str, top_k: int = 6) -> list[RetrievalResult]:
        if top_k <= 0 or not self.passages:
            return []

        return self.search_prepared(query, self.prepare(), top_k)

    def search_prepared(
        self,
        query: str,
        prepared: EmbeddingPreparationResult,
        top_k: int = 6,
    ) -> list[RetrievalResult]:
        if top_k <= 0 or not self.passages:
            return []
        if prepared.metadata is None:
            raise RuntimeError("semantic retrieval has no embedding metadata")

        query_vector = validate_vector(
            self._preparer.encoder.encode_query(query),
            prepared.metadata.dimension,
        )
        scored: list[tuple[float, str]] = []
        for embedding in prepared.embeddings:
            if embedding.passage_id not in self._passage_by_id:
                raise RuntimeError(
                    f"prepared embedding has unknown passage ID: {embedding.passage_id}"
                )
            vector = validate_vector(embedding.vector, prepared.metadata.dimension)
            score = cosine_similarity(
                query_vector,
                vector,
                expected_dimension=prepared.metadata.dimension,
            )
            scored.append((score, embedding.passage_id))

        ordered = sorted(scored, key=lambda item: (-item[0], item[1]))[:top_k]
        return [
            RetrievalResult(
                passage=self._passage_by_id[passage_id],
                score=score,
                method="semantic",
                rank=rank,
            )
            for rank, (score, passage_id) in enumerate(ordered, 1)
        ]
