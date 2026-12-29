from __future__ import annotations

from pathlib import Path
from unittest.mock import Mock, patch

import pytest

streamlit_testing = pytest.importorskip(
    "streamlit.testing.v1", reason="Install the project's [ui] extra for frontend tests."
)
requests = pytest.importorskip(
    "requests", reason="Install the project's [ui] extra for frontend tests."
)
AppTest = streamlit_testing.AppTest

FRONTEND = Path(__file__).parents[1] / "frontend" / "streamlit_app.py"


def _response(ok: bool = True, text: str = "", data=None) -> Mock:
    response = Mock()
    response.ok = ok
    response.text = text
    response.json.return_value = data
    return response


@pytest.mark.parametrize(
    ("assessment", "expected_heading"),
    [
        ("supported", "Supported"),
        ("insufficient", "Insufficient"),
        ("unassessed", "Unassessed"),
        ("contradictory", "Contradictory"),
    ],
)
def test_question_answer_states_and_citations_render(assessment: str, expected_heading: str):
    payload = {
        "state": "unassessed",
        "answerability_assessment": assessment,
        "abstained": assessment != "supported",
        "evidence_available": True,
        "evidence_text": "Retrieved evidence excerpt.",
        "factual_verification": "not_performed",
        "text": "Retrieved evidence excerpt.",
        "citations": [{"passage_id": "p1", "document": "facts.md", "excerpt": "Evidence."}],
        "diagnostics": {"evidence_coverage": 0.5},
        "graph": {"nodes": [{"id": "p1"}], "edges": []},
    }
    with (
        patch("requests.get", return_value=_response(data=[])),
        patch("requests.post", return_value=_response(data=payload)),
    ):
        app = AppTest.from_file(str(FRONTEND)).run()
        app.text_input[0].set_value("What does the document say?")
        app.button[0].click().run()

    assert not app.exception
    assert app.subheader[0].value == f"Answerability: {expected_heading}"
    assert app.text[0].value == "Retrieved evidence excerpt."
    rendered_json = [element.value for element in app.json]
    assert any('"passage_id": "p1"' in value for value in rendered_json)
    assert any('"nodes": [{"id": "p1"}]' in value for value in rendered_json)


def test_api_timeout_is_shown_without_streamlit_exception():
    with (
        patch("requests.get", return_value=_response(data=[])),
        patch("requests.post", side_effect=requests.Timeout("request timed out")),
    ):
        app = AppTest.from_file(str(FRONTEND)).run()
        app.text_input[0].set_value("Question?")
        app.button[0].click().run()

    assert not app.exception
    assert any("Could not ask EvidenceGraph" in error.value for error in app.error)


def test_upload_error_is_reported():
    with (
        patch("requests.get", return_value=_response(data=[])),
        patch("requests.post", return_value=_response(ok=False, text="upload rejected")),
    ):
        app = AppTest.from_file(str(FRONTEND)).run()
        app.file_uploader[0].upload("notes.md", b"Notes", "text/markdown")
        app.run()
        next(button for button in app.button if button.label == "Index document").click()
        app.run()

    assert not app.exception
    assert any(error.value == "upload rejected" for error in app.error)


def test_document_deletion_refreshes_the_document_list():
    document = {"id": "doc-1", "name": "notes.md"}
    with (
        patch(
            "requests.get",
            side_effect=[
                _response(data=[document]),
                _response(data=[document]),
                _response(data=[]),
            ],
        ),
        patch("requests.delete", return_value=_response()) as delete,
    ):
        app = AppTest.from_file(str(FRONTEND)).run()
        next(button for button in app.button if button.label == "Delete").click()
        app.run()

    delete.assert_called_once()
    assert delete.call_args.args[0].endswith("/documents/doc-1")
    assert not app.exception
    assert all(button.label != "Delete" for button in app.button)
