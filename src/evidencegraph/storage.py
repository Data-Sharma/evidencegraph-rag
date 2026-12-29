from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from .models import Document, Passage
from .text import chunk_text


class Store:
    def __init__(self, data_dir: Path):
        data_dir.mkdir(parents=True, exist_ok=True)
        self.data_dir = data_dir
        self.path = data_dir / "evidencegraph.db"
        self._init()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=5.0)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")
        return connection

    def _init(self) -> None:
        with closing(self._connect()) as db, db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY, name TEXT NOT NULL, text TEXT NOT NULL,
                    version TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS passages (
                    id TEXT PRIMARY KEY, document_id TEXT NOT NULL, text TEXT NOT NULL,
                    position INTEGER NOT NULL, FOREIGN KEY(document_id) REFERENCES documents(id)
                );
                CREATE TABLE IF NOT EXISTS graphs (
                    question_id TEXT PRIMARY KEY, payload TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_passages_document_id
                    ON passages(document_id);
                """
            )

    def add_document(self, name: str, text: str, version: str = "unknown") -> Document:
        if not text.strip():
            raise ValueError("document text cannot be empty")
        document_id = hashlib.sha256((name + "\0" + text).encode()).hexdigest()[:16]
        document = Document(document_id, name, text, version)
        with closing(self._connect()) as db, db:
            db.execute("DELETE FROM passages WHERE document_id = ?", (document_id,))
            db.execute(
                "INSERT OR REPLACE INTO documents(id, name, text, version) VALUES (?, ?, ?, ?)",
                (document.id, document.name, document.text, document.version),
            )
            for position, content in enumerate(chunk_text(text)):
                passage_id = f"{document_id}:{position}"
                db.execute(
                    "INSERT OR REPLACE INTO passages(id, document_id, text, position) VALUES (?, ?, ?, ?)",
                    (passage_id, document_id, content, position),
                )
        return document

    def documents(self) -> list[Document]:
        with closing(self._connect()) as db, db:
            rows = db.execute(
                "SELECT id, name, text, version FROM documents ORDER BY name"
            ).fetchall()
        return [Document(row["id"], row["name"], row["text"], row["version"]) for row in rows]

    def passages(self) -> list[Passage]:
        with closing(self._connect()) as db, db:
            rows = db.execute(
                "SELECT p.id, p.document_id, d.name, p.text, p.position, d.version "
                "FROM passages p JOIN documents d ON d.id = p.document_id ORDER BY p.id"
            ).fetchall()
        return [
            Passage(
                row["id"],
                row["document_id"],
                row["name"],
                row["text"],
                row["position"],
                row["version"],
            )
            for row in rows
        ]

    def delete_document(self, document_id: str) -> bool:
        with closing(self._connect()) as db, db:
            passage_rows = db.execute(
                "SELECT id FROM passages WHERE document_id = ?", (document_id,)
            ).fetchall()
            passage_ids = {row["id"] for row in passage_rows}
            graph_rows = db.execute("SELECT question_id, payload FROM graphs").fetchall()
            graph_ids = []
            graph_passage_ids = {f"passage:{passage_id}" for passage_id in passage_ids}
            for row in graph_rows:
                graph = json.loads(row["payload"])
                if any(
                    node.get("kind") == "passage" and node.get("id") in graph_passage_ids
                    for node in graph.get("nodes", [])
                ):
                    graph_ids.append((row["question_id"],))
            db.executemany("DELETE FROM graphs WHERE question_id = ?", graph_ids)
            db.execute("DELETE FROM passages WHERE document_id = ?", (document_id,))
            result = db.execute("DELETE FROM documents WHERE id = ?", (document_id,))
        if result.rowcount == 0:
            return False
        self._invalidate_embedding_caches(passage_ids)
        return True

    def _invalidate_embedding_caches(self, passage_ids: set[str]) -> None:
        if not passage_ids:
            return
        cache_paths = set(self.data_dir.glob("embeddings*.db"))
        cache_paths.update(self.data_dir.glob("embeddings*.sqlite"))
        for cache_path in cache_paths:
            with closing(sqlite3.connect(cache_path)) as db, db:
                exists = db.execute(
                    "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
                    ("embedding_cache",),
                ).fetchone()
                if exists:
                    db.executemany(
                        "DELETE FROM embedding_cache WHERE passage_id = ?",
                        ((passage_id,) for passage_id in passage_ids),
                    )

    def save_graph(self, question_id: str, graph: dict) -> None:
        with closing(self._connect()) as db, db:
            db.execute(
                "INSERT OR REPLACE INTO graphs(question_id, payload) VALUES (?, ?)",
                (question_id, json.dumps(graph)),
            )

    def get_graph(self, question_id: str) -> dict | None:
        with closing(self._connect()) as db, db:
            row = db.execute(
                "SELECT payload FROM graphs WHERE question_id = ?", (question_id,)
            ).fetchone()
        return json.loads(row["payload"]) if row else None
