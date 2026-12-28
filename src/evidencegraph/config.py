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

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            data_dir=Path(os.getenv("EVIDENCEGRAPH_DATA_DIR", "data")),
            provider=os.getenv("EVIDENCEGRAPH_PROVIDER", "mock"),
            model=os.getenv("EVIDENCEGRAPH_MODEL") or None,
            max_upload_mb=int(os.getenv("EVIDENCEGRAPH_MAX_UPLOAD_MB", "10")),
            top_k=max(1, int(os.getenv("EVIDENCEGRAPH_TOP_K", "6"))),
            max_rounds=max(1, int(os.getenv("EVIDENCEGRAPH_MAX_ROUNDS", "2"))),
        )

