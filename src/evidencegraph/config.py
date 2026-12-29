from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_dir: Path = Path("data")
    provider: str = "mock"
    model: str | None = None
    max_upload_mb: int = 10
    top_k: int = 6
    max_rounds: int = 2

    def __post_init__(self) -> None:
        if self.provider != "mock":
            raise ValueError("unsupported provider; only 'mock' is currently implemented")
        if self.model is not None:
            raise ValueError("model selection is unsupported while provider is 'mock'")
        if not 1 <= self.max_upload_mb <= 100:
            raise ValueError("max_upload_mb must be between 1 and 100")
        if not 1 <= self.top_k <= 20:
            raise ValueError("top_k must be between 1 and 20")
        if not 1 <= self.max_rounds <= 3:
            raise ValueError("max_rounds must be between 1 and 3")

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            data_dir=Path(os.getenv("EVIDENCEGRAPH_DATA_DIR", "data")),
            provider=os.getenv("EVIDENCEGRAPH_PROVIDER", "mock"),
            model=os.getenv("EVIDENCEGRAPH_MODEL") or None,
            max_upload_mb=int(os.getenv("EVIDENCEGRAPH_MAX_UPLOAD_MB", "10")),
            top_k=int(os.getenv("EVIDENCEGRAPH_TOP_K", "6")),
            max_rounds=int(os.getenv("EVIDENCEGRAPH_MAX_ROUNDS", "2")),
        )
