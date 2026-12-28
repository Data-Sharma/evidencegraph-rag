from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EmbeddingConfig:
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    revision: str | None = None
    device: str = "cpu"
    batch_size: int = 32
    expected_dimension: int = 384

    def __post_init__(self) -> None:
        if not self.model_name.strip():
            raise ValueError("model_name cannot be empty")
        if not self.device.strip():
            raise ValueError("device cannot be empty")
        if self.batch_size < 1:
            raise ValueError("batch_size must be positive")
        if self.expected_dimension < 1:
            raise ValueError("expected_dimension must be positive")
