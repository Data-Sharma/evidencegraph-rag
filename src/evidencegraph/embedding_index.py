from __future__ import annotations

import argparse
import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from .config import Settings
from .embeddings import (
    DEFAULT_MODEL_NAME,
    EmbeddingCache,
    EmbeddingConfig,
    EmbeddingEncoder,
    EmbeddingMetadata,
    PassageEmbeddingPreparer,
    SentenceTransformersEncoder,
)
from .storage import Store


@dataclass(frozen=True)
class EmbeddingIndexReport:
    passage_count: int
    cache_hits: int
    cache_misses: int
    model_name: str
    revision: str | None
    dimension: int
    elapsed_seconds: float

    def as_dict(self) -> dict[str, int | float | str | None]:
        return asdict(self)


def build_embedding_index(
    data_dir: Path,
    cache_path: Path,
    encoder: EmbeddingEncoder,
    configured_metadata: EmbeddingMetadata | None = None,
) -> EmbeddingIndexReport:
    started = time.perf_counter()
    passages = Store(data_dir).passages()
    result = PassageEmbeddingPreparer(encoder, EmbeddingCache(cache_path)).prepare(passages)
    metadata = result.metadata or configured_metadata
    if metadata is None:
        raise ValueError("configured_metadata is required when the corpus is empty")
    return EmbeddingIndexReport(
        passage_count=len(passages),
        cache_hits=result.cache_hits,
        cache_misses=result.cache_misses,
        model_name=metadata.model_name,
        revision=metadata.revision,
        dimension=metadata.dimension,
        elapsed_seconds=time.perf_counter() - started,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the opt-in EvidenceGraph embedding cache")
    parser.add_argument("--data-dir", type=Path, default=Settings.from_env().data_dir)
    parser.add_argument("--cache", type=Path, required=True, help="SQLite embedding cache path")
    parser.add_argument("--model", default=DEFAULT_MODEL_NAME)
    parser.add_argument("--revision")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--dimension", type=int, default=384)
    args = parser.parse_args()
    try:
        config = EmbeddingConfig(
            model_name=args.model,
            revision=args.revision,
            device=args.device,
            batch_size=args.batch_size,
            expected_dimension=args.dimension,
        )
        report = build_embedding_index(
            args.data_dir,
            args.cache,
            SentenceTransformersEncoder(config),
            EmbeddingMetadata(
                config.model_name,
                config.expected_dimension,
                config.device,
                config.revision,
            ),
        )
    except (RuntimeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report.as_dict(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
