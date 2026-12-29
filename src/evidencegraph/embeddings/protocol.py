from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol, TypeAlias

Vector: TypeAlias = tuple[float, ...]


@dataclass(frozen=True)
class EmbeddingMetadata:
    model_name: str
    dimension: int
    device: str
    revision: str | None = None
    normalization_version: str = "l2-v1"
    encoder_settings: str = "default"


@dataclass(frozen=True)
class EmbeddingBatch:
    vectors: tuple[Vector, ...]
    metadata: EmbeddingMetadata


class EmbeddingEncoder(Protocol):
    @property
    def metadata(self) -> EmbeddingMetadata: ...

    def encode_documents(self, texts: Sequence[str]) -> EmbeddingBatch: ...

    def encode_query(self, query: str) -> Vector: ...
