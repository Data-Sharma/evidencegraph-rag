from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from .protocol import EmbeddingMetadata, Vector
from .vectors import validate_vector


@dataclass(frozen=True)
class EmbeddingCacheIdentity:
    passage_id: str
    passage_text_hash: str
    model_name: str
    model_revision: str | None
    dimension: int
    normalization_version: str

    @classmethod
    def from_text(
        cls,
        passage_id: str,
        passage_text: str,
        metadata: EmbeddingMetadata,
        normalization_version: str = "v1",
    ) -> EmbeddingCacheIdentity:
        return cls(
            passage_id=passage_id,
            passage_text_hash=hashlib.sha256(passage_text.encode("utf-8")).hexdigest(),
            model_name=metadata.model_name,
            model_revision=metadata.revision,
            dimension=metadata.dimension,
            normalization_version=normalization_version,
        )

    def __post_init__(self) -> None:
        if not self.passage_id:
            raise ValueError("passage_id cannot be empty")
        if not self.passage_text_hash:
            raise ValueError("passage_text_hash cannot be empty")
        if not self.model_name:
            raise ValueError("model_name cannot be empty")
        if self.dimension < 1:
            raise ValueError("dimension must be positive")
        if not self.normalization_version:
            raise ValueError("normalization_version cannot be empty")

    @property
    def cache_key(self) -> str:
        payload = json.dumps(
            {
                "dimension": self.dimension,
                "model_name": self.model_name,
                "model_revision": self.model_revision,
                "normalization_version": self.normalization_version,
                "passage_id": self.passage_id,
                "passage_text_hash": self.passage_text_hash,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class EmbeddingCache:
    def __init__(self, database_path: Path):
        if str(database_path) == ":memory:":
            raise ValueError("':memory:' is unsupported; use a persistent SQLite path")
        if str(database_path) != ":memory:":
            database_path.parent.mkdir(parents=True, exist_ok=True)
        self.database_path = database_path
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as db, db:
            db.execute(
                """
                    CREATE TABLE IF NOT EXISTS embedding_cache (
                        cache_key TEXT PRIMARY KEY,
                        passage_id TEXT NOT NULL,
                        passage_text_hash TEXT NOT NULL,
                        model_name TEXT NOT NULL,
                        model_revision TEXT,
                        dimension INTEGER NOT NULL,
                        normalization_version TEXT NOT NULL,
                        vector_json TEXT NOT NULL
                    )
                    """
            )

    def get(self, identity: EmbeddingCacheIdentity) -> Vector | None:
        with closing(self._connect()) as db, db:
            row = db.execute(
                "SELECT vector_json, dimension FROM embedding_cache WHERE cache_key = ?",
                (identity.cache_key,),
            ).fetchone()
            if row is None:
                return None
            try:
                serialized = json.loads(row["vector_json"])
                vector = validate_vector(serialized, identity.dimension)
            except (TypeError, ValueError, json.JSONDecodeError):
                db.execute("DELETE FROM embedding_cache WHERE cache_key = ?", (identity.cache_key,))
                return None
            if row["dimension"] != identity.dimension:
                return None
            return vector

    def put(self, identity: EmbeddingCacheIdentity, vector: Vector) -> None:
        validated = validate_vector(vector, identity.dimension)
        with closing(self._connect()) as db, db:
            db.execute(
                """
                    INSERT OR REPLACE INTO embedding_cache (
                        cache_key, passage_id, passage_text_hash, model_name,
                        model_revision, dimension, normalization_version, vector_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                (
                    identity.cache_key,
                    identity.passage_id,
                    identity.passage_text_hash,
                    identity.model_name,
                    identity.model_revision,
                    identity.dimension,
                    identity.normalization_version,
                    json.dumps(validated, separators=(",", ":")),
                ),
            )

    def invalidate_passage(self, passage_id: str) -> None:
        with closing(self._connect()) as db, db:
            db.execute("DELETE FROM embedding_cache WHERE passage_id = ?", (passage_id,))

    def clear(self) -> None:
        with closing(self._connect()) as db, db:
            db.execute("DELETE FROM embedding_cache")
