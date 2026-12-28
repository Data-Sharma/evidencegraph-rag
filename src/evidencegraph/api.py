from __future__ import annotations

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from .config import Settings
from .service import EvidenceGraphService
from .storage import Store


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    store = Store(settings.data_dir)
    service = EvidenceGraphService(store, settings.top_k, settings.max_rounds)
    app = FastAPI(title="EvidenceGraph RAG", version="0.1.0")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "provider": settings.provider}

    @app.get("/documents")
    def documents() -> list[dict]:
        return [document.__dict__ for document in store.documents()]

    @app.post("/documents")
    async def upload_document(file: UploadFile = File(...)) -> dict:  # noqa: B008
        if not file.filename or not file.filename.lower().endswith((".txt", ".md")):
            raise HTTPException(400, "Only .txt and .md files are supported")
        raw = await file.read()
        if len(raw) > settings.max_upload_mb * 1024 * 1024:
            raise HTTPException(413, "Uploaded file is too large")
        try:
            document = store.add_document(file.filename.replace("\\", "_").replace("/", "_"), raw.decode("utf-8"))
        except UnicodeDecodeError as exc:
            raise HTTPException(400, "File must be UTF-8 text") from exc
        return document.__dict__

    @app.delete("/documents/{document_id}")
    def delete_document(document_id: str) -> dict[str, bool]:
        if not store.delete_document(document_id):
            raise HTTPException(404, "Document not found")
        return {"deleted": True}

    @app.post("/ask")
    def ask(request: AskRequest) -> dict:
        try:
            question_id, answer = service.ask(request.question)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        return {"question_id": question_id, **answer.__dict__, "graph": {
            "nodes": [node.__dict__ for node in answer.graph.nodes],
            "edges": [edge.__dict__ for edge in answer.graph.edges],
        }}

    @app.get("/graphs/{question_id}")
    def graph(question_id: str) -> dict:
        payload = store.get_graph(question_id)
        if payload is None:
            raise HTTPException(404, "Graph not found")
        return payload

    return app


app = create_app()
