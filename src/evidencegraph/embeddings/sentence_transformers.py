from __future__ import annotations

import importlib
from collections.abc import Callable, Sequence
from typing import Any

from .config import DEFAULT_MODEL_NAME, EmbeddingConfig
from .protocol import EmbeddingBatch, EmbeddingMetadata, Vector
from .vectors import normalize_vector


def _default_model_factory(
    model_name: str,
    device: str,
    revision: str | None = None,
) -> Any:
    try:
        module = importlib.import_module("sentence_transformers")
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Sentence Transformers is required for learned embeddings; "
            "install the optional 'semantic' dependency"
        ) from exc
    kwargs: dict[str, str] = {"device": device}
    if revision is not None:
        kwargs["revision"] = revision
    return module.SentenceTransformer(model_name, **kwargs)


class SentenceTransformersEncoder:
    """Lazy adapter for a Sentence Transformers model."""

    def __init__(
        self,
        config: EmbeddingConfig | None = None,
        model_factory: Callable[..., Any] | None = None,
    ) -> None:
        self.config = config or EmbeddingConfig()
        if self.config.model_name != DEFAULT_MODEL_NAME and self.config.revision is None:
            raise ValueError("an explicit revision is required for non-default embedding models")
        self._model_factory = model_factory or _default_model_factory
        self._model: Any | None = None
        self._metadata: EmbeddingMetadata | None = None

    @property
    def metadata(self) -> EmbeddingMetadata:
        self._ensure_model()
        if self._metadata is None:
            raise RuntimeError("embedding model initialization did not provide metadata")
        return self._metadata

    def encode_documents(self, texts: Sequence[str]) -> EmbeddingBatch:
        if not texts:
            return EmbeddingBatch((), self._configured_metadata())
        vectors = self._encode(texts, batch_size=self.config.batch_size)
        return EmbeddingBatch(tuple(vectors), self.metadata)

    def encode_query(self, query: str) -> Vector:
        vectors = self._encode([query], batch_size=1)
        return vectors[0]

    def _ensure_model(self) -> Any:
        if self._model is None:
            model = self._model_factory(
                self.config.model_name,
                device=self.config.device,
                revision=self.config.revision,
            )
            dimension_getter = getattr(model, "get_embedding_dimension", None)
            if dimension_getter is None:
                dimension_getter = model.get_sentence_embedding_dimension
            dimension = dimension_getter()
            if dimension != self.config.expected_dimension:
                raise ValueError(
                    f"model embedding dimension {dimension} does not match "
                    f"expected {self.config.expected_dimension}"
                )
            metadata = self._build_metadata(dimension)
            self._model = model
            self._metadata = metadata
        return self._model

    def _configured_metadata(self) -> EmbeddingMetadata:
        return self._build_metadata(self.config.expected_dimension)

    def _build_metadata(self, dimension: int) -> EmbeddingMetadata:
        return EmbeddingMetadata(
            self.config.model_name,
            dimension,
            self.config.device,
            self.config.revision,
            normalization_version="l2-v1",
            encoder_settings=(
                f"batch_size={self.config.batch_size};normalize_embeddings=false;"
                "post_normalization=l2-v1"
            ),
        )

    def _encode(self, texts: Sequence[str], batch_size: int) -> list[Vector]:
        model = self._ensure_model()
        encoded = model.encode(
            list(texts),
            batch_size=batch_size,
            convert_to_numpy=True,
            normalize_embeddings=False,
            show_progress_bar=False,
        )
        rows = [encoded] if len(texts) == 1 and self._is_vector(encoded) else list(encoded)
        if len(rows) != len(texts):
            raise ValueError(f"model returned {len(rows)} vectors for {len(texts)} inputs")
        return [normalize_vector(row, self.config.expected_dimension) for row in rows]

    @staticmethod
    def _is_vector(value: Any) -> bool:
        try:
            first = value[0]
        except (IndexError, KeyError, TypeError):
            return False
        return not hasattr(first, "__iter__")
