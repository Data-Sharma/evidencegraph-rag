"""Embedding interfaces and dependency-free test implementations."""

from .cache import EmbeddingCache, EmbeddingCacheIdentity
from .config import DEFAULT_MODEL_NAME, DEFAULT_MODEL_REVISION, EmbeddingConfig
from .fake import FakeEmbeddingEncoder
from .preparation import EmbeddingPreparationResult, PassageEmbeddingPreparer, PreparedEmbedding
from .protocol import EmbeddingBatch, EmbeddingEncoder, EmbeddingMetadata, Vector
from .sentence_transformers import SentenceTransformersEncoder
from .vectors import (
    cosine_similarity,
    normalize_vector,
    validate_vector,
)

__all__ = [
    "DEFAULT_MODEL_NAME",
    "DEFAULT_MODEL_REVISION",
    "EmbeddingBatch",
    "EmbeddingCache",
    "EmbeddingCacheIdentity",
    "EmbeddingConfig",
    "EmbeddingEncoder",
    "EmbeddingMetadata",
    "EmbeddingPreparationResult",
    "FakeEmbeddingEncoder",
    "PassageEmbeddingPreparer",
    "PreparedEmbedding",
    "SentenceTransformersEncoder",
    "Vector",
    "cosine_similarity",
    "normalize_vector",
    "validate_vector",
]
