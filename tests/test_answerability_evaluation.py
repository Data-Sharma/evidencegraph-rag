import json
import sys
from pathlib import Path

import pytest

import evidencegraph.answerability_evaluation as answerability_module
from evidencegraph.answerability_evaluation import (
    evaluate_application_answerability,
    main,
    summarize_answerability,
)
from evidencegraph.evaluation import load_passages
from evidencegraph.models import EvidenceState


def outcome(
    question_id: str,
    answerable: bool,
    state: EvidenceState,
    citations: list[str] | None = None,
    relevant: list[str] | None = None,
    question_type: str = "unspecified",
) -> dict:
    abstained = state.abstains
    return {
        "question_id": question_id,
        "question_type": question_type,
        "answerable": answerable,
        "state": state.value,
        "answerability_assessment": "insufficient" if abstained else "supported",
        "abstained": abstained,
        "evidence_available": bool(citations),
        "answer_generation": "not_generated" if abstained else "extractive",
        "factual_verification": "not_performed",
        "relevant_passage_ids": relevant or [],
        "citation_ids": citations or [],
        "verified_claim_count": 0,
        "claim_count": int(not state.abstains),
    }


def test_state_policy_maps_partial_and_unassessed_to_response_not_abstention():
    assert EvidenceState.PARTIAL.abstains is False
    assert EvidenceState.SUFFICIENT.abstains is False
    assert EvidenceState.UNASSESSED.abstains is False
    assert EvidenceState.CONFLICTING.abstains is True
    assert EvidenceState.INSUFFICIENT.abstains is True
    assert EvidenceState.UNAVAILABLE.abstains is True


def test_confusion_matrix_metrics_and_citation_denominators():
    observed = [
        outcome("answer", True, EvidenceState.UNASSESSED, ["p1", "outside"], ["p1"]),
        outcome("false-abstain", True, EvidenceState.INSUFFICIENT, ["p2"], ["p2"]),
        outcome("correct-abstain", False, EvidenceState.UNAVAILABLE),
        outcome("missed-abstain", False, EvidenceState.UNASSESSED, ["p3"]),
    ]

    metrics = summarize_answerability(observed, {"p1", "p2", "p3"})

    assert metrics["confusion_matrix_abstention_positive"] == {
        "true_positive_abstention": 1,
        "false_positive_abstention": 1,
        "true_negative_abstention": 1,
        "false_negative_abstention": 1,
    }
    assert metrics["metrics"]["abstention_precision"] == pytest.approx(0.5)
    assert metrics["metrics"]["abstention_recall"] == pytest.approx(0.5)
    assert metrics["metrics"]["abstention_f1"] == pytest.approx(0.5)
    assert metrics["metrics"]["answerability_classification_accuracy"] == pytest.approx(0.5)
    assert metrics["metrics"]["false_abstention_rate"] == pytest.approx(0.5)
    assert metrics["metrics"]["missed_abstention_rate"] == pytest.approx(0.5)
    assert metrics["metrics"]["answer_coverage"] == pytest.approx(0.5)
    assert metrics["metrics"]["definitive_answer_coverage"] == pytest.approx(0.5)
    assert metrics["metrics"]["evidence_retrieval_coverage"] == pytest.approx(0.75)
    assert metrics["metrics"]["citation_precision_against_relevance_labels"] == pytest.approx(0.5)
    assert metrics["metrics"]["citation_recall_against_relevance_labels"] == 1.0
    assert metrics["metrics"]["citation_validity"] == pytest.approx(0.75)
    assert metrics["metric_denominators"]["citation_precision_against_relevance_labels"] == 4
    assert metrics["metrics"]["selective_risk"] is None
    assert metrics["metrics"]["false_verification_rate"] is None
    assert metrics["claim_counts"]["marked_verified"] == 0


def test_all_answerable_and_all_unanswerable_zero_denominators():
    answerable = summarize_answerability(
        [outcome("a", True, EvidenceState.UNASSESSED)],
        set(),
    )
    assert answerable["metrics"]["answerability_classification_accuracy"] == 1.0
    assert answerable["metrics"]["false_abstention_rate"] == 0.0
    assert answerable["metrics"]["abstention_precision"] is None
    assert answerable["metrics"]["abstention_recall"] is None
    assert answerable["metrics"]["missed_abstention_rate"] is None
    assert answerable["metrics"]["citation_precision_against_relevance_labels"] is None

    unanswerable = summarize_answerability(
        [outcome("u", False, EvidenceState.UNAVAILABLE)],
        set(),
    )
    assert unanswerable["metrics"]["answerability_classification_accuracy"] == 1.0
    assert unanswerable["metrics"]["abstention_precision"] == 1.0
    assert unanswerable["metrics"]["abstention_recall"] == 1.0
    assert unanswerable["metrics"]["false_abstention_rate"] is None
    assert unanswerable["metrics"]["citation_recall_against_relevance_labels"] is None

    empty = summarize_answerability([], set())
    assert empty["metrics"]["answerability_classification_accuracy"] is None
    assert empty["metrics"]["answer_coverage"] is None
    assert empty["question_count"] == 0


def test_service_evaluation_covers_answerable_and_absent_answer_questions(tmp_path: Path):
    documents = tmp_path / "documents"
    documents.mkdir()
    (documents / "alpha.md").write_text("Alpha stores keys for a limited time.", encoding="utf-8")
    corpus = load_passages(documents)
    questions_path = tmp_path / "questions.jsonl"
    questions_path.write_text(
        "\n".join(
            json.dumps(question)
            for question in [
                {
                    "id": "answerable",
                    "question": "What does alpha store?",
                    "answerable": True,
                    "relevant_passage_ids": [corpus[0].id],
                    "relevance_reasons": {corpus[0].id: "The passage says what alpha stores."},
                    "question_type": "fact_lookup",
                },
                {
                    "id": "absent",
                    "question": "What is the unmentioned astronomical observatory?",
                    "answerable": False,
                    "relevant_passage_ids": [],
                    "relevance_reasons": {},
                    "question_type": "ambiguous",
                },
                {
                    "id": "lexical-distractor",
                    "question": "What is alpha's weather forecast?",
                    "answerable": False,
                    "relevant_passage_ids": [],
                    "relevance_reasons": {},
                    "question_type": "hard_negative",
                },
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    result = evaluate_application_answerability(documents, questions_path)

    assert result["method"] == (
        "EvidenceGraphService.ask (lexical retrieval + offline answerability verifier)"
    )
    assert result["question_count"] == 3
    assert result["answerable_question_count"] == 1
    assert result["unanswerable_question_count"] == 2
    assert result["confusion_matrix_abstention_positive"] == {
        "true_positive_abstention": 2,
        "false_positive_abstention": 0,
        "true_negative_abstention": 1,
        "false_negative_abstention": 0,
    }
    assert result["metrics"]["missed_abstention_rate"] == 0.0
    assert result["ambiguous_question_count"] == 1
    assert result["by_question_type"]["hard_negative"]["question_count"] == 1
    assert result["unavailable_metric_reasons"]["unsupported_answer_rate"]
    assert result["per_question"][1]["state"] == EvidenceState.UNAVAILABLE.value
    assert result["per_question"][2]["state"] == EvidenceState.UNASSESSED.value
    assert result["per_question"][2]["abstained"] is True
    assert result["metrics"]["evidence_retrieval_coverage"] == pytest.approx(2 / 3)
    assert result["metrics"]["definitive_answer_coverage"] == pytest.approx(1 / 3)


def test_evaluator_rejects_invalid_limits_and_empty_document_sets(tmp_path: Path):
    documents = tmp_path / "empty-documents"
    documents.mkdir()
    questions = tmp_path / "empty-questions.jsonl"
    questions.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="top_k must be positive"):
        evaluate_application_answerability(documents, questions, top_k=0)
    with pytest.raises(ValueError, match="max_rounds must be positive"):
        evaluate_application_answerability(documents, questions, max_rounds=0)
    with pytest.raises(ValueError, match="contains no Markdown passages"):
        evaluate_application_answerability(documents, questions)


def test_evaluator_cli_records_dirty_worktree_and_writes_new_result(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    output = tmp_path / "answerability.json"
    monkeypatch.setattr(
        answerability_module,
        "_git_provenance",
        lambda: {
            "git_commit": "test-commit",
            "git_worktree_clean": False,
            "git_provenance_error": None,
        },
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "answerability-evaluation",
            "--documents",
            str(Path(__file__).parents[1] / "evaluation" / "fixtures" / "documents"),
            "--questions",
            str(Path(__file__).parents[1] / "evaluation" / "fixtures" / "questions.jsonl"),
            "--output",
            str(output),
        ],
    )

    main()
    capsys.readouterr()

    result = json.loads(output.read_text(encoding="utf-8"))
    assert result["execution"]["git_commit"]
    assert result["execution"]["git_worktree_clean"] is False
    assert result["question_count"] == 26


def test_evaluator_cli_refuses_to_overwrite_before_running(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    output = tmp_path / "existing.json"
    original = '{"keep": true}\n'
    output.write_text(original, encoding="utf-8")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "answerability-evaluation",
            "--documents",
            str(tmp_path),
            "--questions",
            str(tmp_path / "questions.jsonl"),
            "--output",
            str(output),
        ],
    )
    monkeypatch.setattr(
        answerability_module,
        "evaluate_application_answerability",
        lambda *_args, **_kwargs: pytest.fail("evaluation must not run"),
    )

    with pytest.raises(SystemExit) as error:
        main()

    assert error.value.code == 2
    assert output.read_text(encoding="utf-8") == original
