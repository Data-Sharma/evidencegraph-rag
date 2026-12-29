from pathlib import Path

from fastapi.testclient import TestClient

from evidencegraph.api import create_app
from evidencegraph.config import Settings
from evidencegraph.storage import Store


def test_api_end_to_end(tmp_path: Path):
    client = TestClient(create_app(Settings(data_dir=tmp_path)))
    assert client.get("/health").json()["status"] == "ok"
    response = client.post(
        "/documents",
        files={
            "file": ("facts.md", b"The project uses SQLite for local persistence.", "text/markdown")
        },
    )
    assert response.status_code == 200
    answer = client.post("/ask", json={"question": "What does the project use for persistence?"})
    assert answer.status_code == 200
    payload = answer.json()
    assert payload["citations"][0]["document"] == "facts.md"
    assert payload["state"] == "unassessed"
    assert payload["answerability_assessment"] == "supported"
    assert payload["abstained"] is False
    assert payload["definitive_answer"]
    assert payload["factual_verification"] == "not_performed"
    assert payload["graph"]["nodes"]
    assert client.get(f"/graphs/{payload['question_id']}").status_code == 200


def test_api_abstention_keeps_related_evidence_visible(tmp_path: Path):
    client = TestClient(create_app(Settings(data_dir=tmp_path)))
    client.post(
        "/documents",
        files={
            "file": (
                "facts.md",
                b"The project uses SQLite for local persistence.",
                "text/markdown",
            )
        },
    )

    response = client.post(
        "/ask", json={"question": "What was the 2024 launch date of the SQLite project?"}
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["evidence_available"] is True
    assert payload["abstained"] is True
    assert payload["answerability_assessment"] == "insufficient"
    assert payload["definitive_answer"] is None
    assert payload["citations"]
    assert payload["evidence_text"]
    assert payload["graph"]["nodes"]


def test_api_rejects_empty_or_unsupported_upload(tmp_path: Path):
    client = TestClient(create_app(Settings(data_dir=tmp_path)))
    assert client.post("/ask", json={"question": ""}).status_code == 422
    assert (
        client.post("/documents", files={"file": ("x.pdf", b"no", "application/pdf")}).status_code
        == 400
    )
    assert (
        client.post("/documents", files={"file": ("empty.md", b"", "text/markdown")}).status_code
        == 400
    )
    assert (
        client.post(
            "/documents", files={"file": ("spaces.txt", b" \n\t", "text/plain")}
        ).status_code
        == 400
    )
    assert (
        client.post("/documents", files={"file": ("bad.txt", b"\xff", "text/plain")}).status_code
        == 400
    )


def test_document_list_and_missing_resource_responses(tmp_path: Path):
    client = TestClient(create_app(Settings(data_dir=tmp_path)))

    assert client.get("/documents").json() == []
    assert client.get("/graphs/missing").status_code == 404
    assert client.delete("/documents/missing").status_code == 404
    uploaded = client.post(
        "/documents",
        files={"file": ("facts.md", b"A short indexed fact.", "text/markdown")},
    )
    assert uploaded.status_code == 200
    assert [document["name"] for document in client.get("/documents").json()] == ["facts.md"]


def test_upload_body_limit_and_path_filename_sanitization(tmp_path: Path):
    client = TestClient(create_app(Settings(data_dir=tmp_path, max_upload_mb=1)))
    oversized_file = client.post(
        "/documents",
        files={"file": ("large.md", b"x" * (1024 * 1024 + 1), "text/markdown")},
    )
    oversized_request = client.post(
        "/documents",
        files={"file": ("large.md", b"x" * (1024 * 1024 + 128 * 1024 + 1), "text/markdown")},
    )
    assert oversized_file.status_code == 413
    assert oversized_request.status_code == 413
    assert oversized_request.json()["detail"] == "Uploaded request is too large"
    accepted = client.post(
        "/documents",
        files={"file": ("..\\private\\facts.md", b"Safe content.", "text/markdown")},
    )
    assert accepted.status_code == 200
    assert accepted.json()["name"] == "facts.md"


def test_deletion_removes_passages_graphs_and_embedding_cache_entries(tmp_path: Path):
    from evidencegraph.embeddings import (
        EmbeddingCache,
        EmbeddingCacheIdentity,
        EmbeddingMetadata,
    )

    store = Store(tmp_path)
    document = store.add_document("private.md", "private document data")
    passage = store.passages()[0]
    cache = EmbeddingCache(tmp_path / "embeddings.db")
    identity = EmbeddingCacheIdentity.from_text(
        passage.id, passage.text, EmbeddingMetadata("fake", 2, "cpu")
    )
    cache.put(identity, (1.0, 0.0))
    store.save_graph(
        "question-id",
        {
            "nodes": [{"id": f"passage:{passage.id}", "kind": "passage", "label": passage.text}],
            "edges": [],
        },
    )

    assert store.delete_document(document.id)

    assert store.passages() == []
    assert store.get_graph("question-id") is None
    assert cache.get(identity) is None
    response = TestClient(create_app(Settings(data_dir=tmp_path))).get("/documents")
    assert all(item["id"] != document.id for item in response.json())


def test_settings_reject_unsupported_provider_and_invalid_limits(tmp_path: Path):
    import pytest

    with pytest.raises(ValueError, match="unsupported provider"):
        Settings(data_dir=tmp_path, provider="hosted")
    with pytest.raises(ValueError, match="top_k"):
        Settings(data_dir=tmp_path, top_k=21)
    with pytest.raises(ValueError, match="model selection"):
        Settings(data_dir=tmp_path, model="unused-model")
