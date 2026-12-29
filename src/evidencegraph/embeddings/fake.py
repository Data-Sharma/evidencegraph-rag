from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence

from .config import EmbeddingConfig
from .protocol import EmbeddingBatch, EmbeddingMetadata, Vector
from .vectors import normalize_vector, validate_vector


class FakeEmbeddingEncoder:
    """Deterministic encoder with optional exact vectors for focused tests."""

    def __init__(
        self,
        config: EmbeddingConfig | None = None,
        document_vectors: Mapping[str, Sequence[float]] | None = None,
        query_vectors: Mapping[str, Sequence[float]] | None = None,
    ) -> None:
        self.config = config or EmbeddingConfig(expected_dimension=8, model_name="fake")
        self._metadata = EmbeddingMetadata(
            self.config.model_name,
            self.config.expected_dimension,
            self.config.device,
            self.config.revision,
            encoder_settings=f"fake-batch-size={self.config.batch_size}",
        )
        self._document_vectors = {
            text: validate_vector(vector, self.config.expected_dimension)
            for text, vector in (document_vectors or {}).items()
        }
        self._query_vectors = {
            text: validate_vector(vector, self.config.expected_dimension)
            for text, vector in (query_vectors or {}).items()
        }

    @property
    def metadata(self) -> EmbeddingMetadata:
        return self._metadata

    def encode_documents(self, texts: Sequence[str]) -> EmbeddingBatch:
        vectors = tuple(self._vector_for(text, self._document_vectors) for text in texts)
        return EmbeddingBatch(vectors, self.metadata)

    def encode_query(self, query: str) -> Vector:
        return self._vector_for(query, self._query_vectors)

    def _vector_for(self, text: str, overrides: Mapping[str, Vector]) -> Vector:
        if text in overrides:
            return overrides[text]
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        raw = tuple(
            (digest[index % len(digest)] / 255.0) * 2.0 - 1.0
            for index in range(self.config.expected_dimension)
        )
        return normalize_vector(raw, self.config.expected_dimension)
