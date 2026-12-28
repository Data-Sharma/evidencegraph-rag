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
        self.path = data_dir / "evidencegraph.db"
        self._init()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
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
            rows = db.execute("SELECT id, name, text, version FROM documents ORDER BY name").fetchall()
        return [Document(row["id"], row["name"], row["text"], row["version"]) for row in rows]

    def passages(self) -> list[Passage]:
        with closing(self._connect()) as db, db:
            rows = db.execute(
                "SELECT p.id, p.document_id, d.name, p.text, p.position, d.version "
                "FROM passages p JOIN documents d ON d.id = p.document_id ORDER BY p.id"
            ).fetchall()
        return [
            Passage(row["id"], row["document_id"], row["name"], row["text"], row["position"], row["version"])
            for row in rows
        ]

    def delete_document(self, document_id: str) -> bool:
        with closing(self._connect()) as db, db:
            result = db.execute("DELETE FROM documents WHERE id = ?", (document_id,))
            db.execute("DELETE FROM passages WHERE document_id = ?", (document_id,))
        return result.rowcount > 0

    def save_graph(self, question_id: str, graph: dict) -> None:
        with closing(self._connect()) as db, db:
            db.execute(
                "INSERT OR REPLACE INTO graphs(question_id, payload) VALUES (?, ?)",
                (question_id, json.dumps(graph)),
            )

    def get_graph(self, question_id: str) -> dict | None:
        with closing(self._connect()) as db, db:
            row = db.execute("SELECT payload FROM graphs WHERE question_id = ?", (question_id,)).fetchone()
        return json.loads(row["payload"]) if row else None
