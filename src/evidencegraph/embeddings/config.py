from __future__ import annotations

from dataclasses import dataclass

DEFAULT_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_MODEL_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"


@dataclass(frozen=True)
class EmbeddingConfig:
    model_name: str = DEFAULT_MODEL_NAME
    revision: str | None = None
    device: str = "cpu"
    batch_size: int = 32
    expected_dimension: int = 384

    def __post_init__(self) -> None:
        if not self.model_name.strip():
            raise ValueError("model_name cannot be empty")
        if self.revision is not None and not self.revision.strip():
            raise ValueError("revision cannot be empty")
        if self.model_name == DEFAULT_MODEL_NAME and self.revision is None:
            object.__setattr__(self, "revision", DEFAULT_MODEL_REVISION)
        if not self.device.strip():
            raise ValueError("device cannot be empty")
        if self.batch_size < 1:
            raise ValueError("batch_size must be positive")
        if self.expected_dimension < 1:
            raise ValueError("expected_dimension must be positive")
