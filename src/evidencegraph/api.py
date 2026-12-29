from __future__ import annotations

from collections.abc import Callable

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from starlette.responses import JSONResponse

from .config import Settings
from .service import EvidenceGraphService
from .storage import Store


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)


class _RequestBodyTooLarge(Exception):
    pass


class UploadRequestLimitMiddleware:
    def __init__(self, app: Callable, max_bytes: int):
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST" or scope["path"] != "/documents":
            await self.app(scope, receive, send)
            return

        content_length = next(
            (value for key, value in scope.get("headers", []) if key.lower() == b"content-length"),
            None,
        )
        if content_length is not None and int(content_length) > self.max_bytes:
            response = JSONResponse({"detail": "Uploaded request is too large"}, status_code=413)
            await response(scope, receive, send)
            return

        received = 0

        async def limited_receive():
            nonlocal received
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > self.max_bytes:
                    raise _RequestBodyTooLarge
            return message

        try:
            await self.app(scope, limited_receive, send)
        except _RequestBodyTooLarge:
            response = JSONResponse({"detail": "Uploaded request is too large"}, status_code=413)
            await response(scope, receive, send)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    store = Store(settings.data_dir)
    service = EvidenceGraphService(store, settings.top_k, settings.max_rounds)
    app = FastAPI(title="EvidenceGraph RAG", version="0.1.0")
    app.add_middleware(
        UploadRequestLimitMiddleware,
        max_bytes=settings.max_upload_mb * 1024 * 1024 + 128 * 1024,
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "provider": settings.provider}

    @app.get("/documents")
    def documents() -> list[dict]:
        return [document.__dict__ for document in store.documents()]

    @app.post("/documents")
    async def upload_document(file: UploadFile = File(...)) -> dict:  # noqa: B008
        if not file.filename:
            raise HTTPException(400, "Only .txt and .md files are supported")
        filename = file.filename.replace("\\", "/").rsplit("/", 1)[-1].strip()
        if not filename or not filename.lower().endswith((".txt", ".md")):
            raise HTTPException(400, "Only .txt and .md files are supported")
        limit = settings.max_upload_mb * 1024 * 1024
        try:
            raw = await file.read(limit + 1)
            if len(raw) > limit:
                raise HTTPException(413, "Uploaded file is too large")
            text = raw.decode("utf-8")
            document = store.add_document(filename, text)
        except UnicodeDecodeError as exc:
            raise HTTPException(400, "File must be UTF-8 text") from exc
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        finally:
            await file.close()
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
        return {
            "question_id": question_id,
            **answer.__dict__,
            "graph": {
                "nodes": [node.__dict__ for node in answer.graph.nodes],
                "edges": [edge.__dict__ for edge in answer.graph.edges],
            },
        }

    @app.get("/graphs/{question_id}")
    def graph(question_id: str) -> dict:
        payload = store.get_graph(question_id)
        if payload is None:
            raise HTTPException(404, "Graph not found")
        return payload

    return app


app = create_app()
