from pathlib import Path

from fastapi.testclient import TestClient

from evidencegraph.api import create_app
from evidencegraph.config import Settings


def test_api_end_to_end(tmp_path: Path):
    client = TestClient(create_app(Settings(data_dir=tmp_path)))
    assert client.get("/health").json()["status"] == "ok"
    response = client.post(
        "/documents",
        files={"file": ("facts.md", b"The project uses SQLite for local persistence.", "text/markdown")},
    )
    assert response.status_code == 200
    answer = client.post("/ask", json={"question": "What does the project use for persistence?"})
    assert answer.status_code == 200
    payload = answer.json()
    assert payload["citations"][0]["document"] == "facts.md"
    assert payload["graph"]["nodes"]
    assert client.get(f"/graphs/{payload['question_id']}").status_code == 200


def test_api_rejects_empty_or_unsupported_upload(tmp_path: Path):
    client = TestClient(create_app(Settings(data_dir=tmp_path)))
    assert client.post("/ask", json={"question": ""}).status_code == 422
    assert client.post("/documents", files={"file": ("x.pdf", b"no", "application/pdf")}).status_code == 400
