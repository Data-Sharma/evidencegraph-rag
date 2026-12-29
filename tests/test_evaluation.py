import json
import sys
from pathlib import Path

import pytest

import evidencegraph.evaluation as evaluation_module
from evidencegraph.embeddings import EmbeddingConfig, FakeEmbeddingEncoder
from evidencegraph.evaluation import (
    EvaluationQuestion,
    _retrieved_ids,
    evaluate,
    load_passages,
    load_questions,
    main,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from evidencegraph.models import Passage, RetrievalResult

FIXTURES = Path(__file__).parents[1] / "evaluation" / "fixtures"
HELDOUT = Path(__file__).parents[1] / "evaluation" / "heldout"


def test_metric_calculations():
    retrieved = ["a", "b", "c"]
    relevant = {"b", "d"}
    assert recall_at_k(retrieved, relevant, 1) == 0
    assert recall_at_k(retrieved, relevant, 3) == 0.5
    assert precision_at_k(retrieved, relevant, 3) == pytest.approx(1 / 3)
    assert reciprocal_rank(retrieved, relevant) == 0.5
    assert recall_at_k(["x", "y"], {"a", "b"}, 2) == 0
    assert precision_at_k(["a", "x", "b"], {"a", "b"}, 2) == 0.5
    assert reciprocal_rank(["x", "y"], {"a", "b"}) == 0


def test_ties_use_stable_passage_id_order():
    class EqualScoreRetriever:
        def search(self, question, k, methods):
            passage_a = Passage("a", "doc", "a.md", "a", 0, "fixture")
            passage_b = Passage("b", "doc", "b.md", "b", 0, "fixture")
            return [
                RetrievalResult(passage_b, 1.0, "test", 1),
                RetrievalResult(passage_a, 1.0, "test", 2),
            ]

    assert _retrieved_ids(EqualScoreRetriever(), "question", "bm25", 2) == ["a", "b"]


def test_fixture_labels_resolve_to_passages():
    passages = load_passages(FIXTURES / "documents")
    questions = load_questions(
        FIXTURES / "questions.jsonl",
        {passage.id for passage in passages},
    )
    assert len(passages) == 40
    assert len(questions) == 26
    assert any(len(question.relevant_passage_ids) == 2 for question in questions)
    assert sum(not question.answerable for question in questions) == 3
    assert all(
        set(question.relevance_reasons) == set(question.relevant_passage_ids)
        for question in questions
    )


def test_unknown_labels_are_rejected(tmp_path: Path):
    question_file = tmp_path / "questions.jsonl"
    question_file.write_text(
        json.dumps(
            {
                "id": "bad",
                "question": "Unknown?",
                "answerable": True,
                "relevant_passage_ids": ["missing"],
                "relevance_reasons": {"missing": "test"},
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown passage IDs"):
        load_questions(question_file, set())


def test_non_object_question_records_are_rejected(tmp_path: Path):
    question_file = tmp_path / "questions.jsonl"
    question_file.write_text("[]\n", encoding="utf-8")

    with pytest.raises(ValueError, match="invalid evaluation record at line 1"):
        load_questions(question_file, set())


def test_evaluation_is_deterministic():
    passages = load_passages(FIXTURES / "documents")
    questions = load_questions(
        FIXTURES / "questions.jsonl",
        {passage.id for passage in passages},
    )
    assert evaluate(passages, questions) == evaluate(passages, questions)


def test_unanswerable_questions_are_excluded_from_retrieval_metrics():
    passages = load_passages(FIXTURES / "documents")
    answerable = EvaluationQuestion(
        "answerable",
        "SQLite",
        True,
        frozenset({passages[-1].id}),
        {passages[-1].id: "contains SQLite"},
    )
    unanswerable = EvaluationQuestion("unknown", "unavailable fact", False, frozenset(), {})
    results = evaluate(passages, [answerable, unanswerable])
    assert results["question_count"] == 2
    assert results["answerable_question_count"] == 1
    assert results["abstention"]["status"] == "not_implemented"


def test_semantic_evaluation_is_opt_in_and_reports_metadata_and_cache(tmp_path: Path):
    passages = load_passages(FIXTURES / "documents")
    questions = load_questions(
        FIXTURES / "questions.jsonl",
        {passage.id for passage in passages},
    )
    encoder = FakeEmbeddingEncoder(EmbeddingConfig(model_name="fake", expected_dimension=4))
    cache_path = tmp_path / "semantic.db"

    baseline = evaluate(passages, questions)
    semantic = evaluate(
        passages,
        questions,
        semantic_encoder=encoder,
        semantic_cache_path=cache_path,
    )

    assert set(baseline["methods"]) == {"bm25", "token_overlap", "hybrid"}
    assert set(semantic["methods"]) == {
        "bm25",
        "token_overlap",
        "hybrid",
        "semantic",
    }
    assert semantic["question_count"] == baseline["question_count"]
    assert semantic["answerable_question_count"] == baseline["answerable_question_count"]
    assert semantic["semantic"]["model_name"] == "fake"
    assert semantic["semantic"]["dimension"] == 4
    assert semantic["semantic"]["device"] == "cpu"
    assert semantic["semantic"]["cache_hits"] == 0
    assert semantic["semantic"]["cache_misses"] == len(passages)
    assert "elapsed_seconds" not in semantic["semantic"]

    second = evaluate(
        passages,
        questions,
        semantic_encoder=encoder,
        semantic_cache_path=cache_path,
    )
    assert second["semantic"]["cache_hits"] == len(passages)
    assert second["semantic"]["cache_misses"] == 0


def test_semantic_evaluation_requires_both_opt_in_components(tmp_path: Path):
    passages = load_passages(FIXTURES / "documents")
    questions = load_questions(
        FIXTURES / "questions.jsonl",
        {passage.id for passage in passages},
    )
    encoder = FakeEmbeddingEncoder(EmbeddingConfig(model_name="fake", expected_dimension=4))
    with pytest.raises(ValueError, match="both semantic_encoder and semantic_cache_path"):
        evaluate(passages, questions, semantic_encoder=encoder)
    with pytest.raises(ValueError, match="both semantic_encoder and semantic_cache_path"):
        evaluate(passages, questions, semantic_cache_path=tmp_path / "semantic.db")


def test_timing_is_opt_in_for_machine_readable_reports(tmp_path: Path):
    passages = load_passages(FIXTURES / "documents")
    questions = load_questions(
        FIXTURES / "questions.jsonl",
        {passage.id for passage in passages},
    )
    encoder = FakeEmbeddingEncoder(EmbeddingConfig(model_name="fake", expected_dimension=4))
    result = evaluate(
        passages,
        questions,
        semantic_encoder=encoder,
        semantic_cache_path=tmp_path / "semantic.db",
        include_timing=True,
    )
    assert result["timing"]["evaluation_elapsed_seconds"] >= 0
    assert all(result["methods"][method]["elapsed_seconds"] >= 0 for method in result["methods"])


def test_evaluation_cli_refuses_to_overwrite_results(tmp_path: Path, monkeypatch):
    output = tmp_path / "historical.json"
    original = '{"preserve": true}\n'
    output.write_text(original, encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["evidencegraph-evaluate", "--output", str(output)])

    with pytest.raises(SystemExit) as error:
        main()

    assert error.value.code == 2
    assert output.read_text(encoding="utf-8") == original


def test_semantic_cli_requires_revision_for_custom_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "evidencegraph-evaluate",
            "--semantic",
            "--model",
            "custom/model",
            "--output",
            str(tmp_path / "semantic.json"),
        ],
    )

    with pytest.raises(SystemExit) as error:
        main()

    assert error.value.code == 2


def test_evaluation_cli_records_reproducibility_metadata_with_fake_encoder(
    tmp_path: Path, monkeypatch, capsys: pytest.CaptureFixture[str]
):
    output = tmp_path / "semantic.json"
    cache = tmp_path / "semantic-cache.db"
    monkeypatch.setattr(
        evaluation_module,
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
            "evidencegraph-evaluate",
            "--documents",
            str(FIXTURES / "documents"),
            "--questions",
            str(FIXTURES / "questions.jsonl"),
            "--semantic",
            "--cache",
            str(cache),
            "--output",
            str(output),
        ],
    )
    monkeypatch.setattr(
        evaluation_module,
        "SentenceTransformersEncoder",
        lambda config: FakeEmbeddingEncoder(config),
    )

    main()
    capsys.readouterr()

    result = json.loads(output.read_text(encoding="utf-8"))
    assert result["dataset"]["document_count"] == 8
    assert result["dataset"]["passage_count"] == 40
    assert result["dataset"]["question_count"] == 26
    assert len(result["dataset"]["document_manifest_sha256"]) == 64
    assert len(result["dataset"]["questions_sha256"]) == 64
    assert result["configuration"]["semantic_opt_in"] is True
    assert result["configuration"]["semantic_model"]["revision"] == EmbeddingConfig().revision
    assert result["execution"]["git_commit"]
    assert result["execution"]["git_worktree_clean"] is False
    assert result["execution"]["git_provenance_error"] is None
    assert "sentence-transformers" in result["execution"]["dependency_versions"]


def test_git_provenance_reports_timeout_and_failure(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(evaluation_module.shutil, "which", lambda _name: "C:\\git.exe")

    def timeout(*_args, **_kwargs):
        raise evaluation_module.subprocess.TimeoutExpired("git", 5)

    monkeypatch.setattr(evaluation_module.subprocess, "run", timeout)

    assert evaluation_module._git_provenance() == {
        "git_commit": None,
        "git_worktree_clean": None,
        "git_provenance_error": "git_command_timeout",
    }

    def missing_executable(*_args, **_kwargs):
        raise OSError("missing executable")

    monkeypatch.setattr(evaluation_module.subprocess, "run", missing_executable)
    assert evaluation_module._git_provenance() == {
        "git_commit": None,
        "git_worktree_clean": None,
        "git_provenance_error": "git_command_failed",
    }


def test_heldout_dataset_is_separate_and_labels_resolve():
    passages = load_passages(HELDOUT / "documents")
    questions = load_questions(
        HELDOUT / "questions.jsonl",
        {passage.id for passage in passages},
    )
    assert (FIXTURES / "documents") != (HELDOUT / "documents")
    assert len(passages) == 6
    assert len(questions) == 19
    assert sum(question.answerable for question in questions) == 17
    assert sum(not question.answerable for question in questions) == 2
    assert any(len(question.relevant_passage_ids) > 1 for question in questions)
    assert all(
        set(question.relevance_reasons) == set(question.relevant_passage_ids)
        for question in questions
    )


def test_question_type_defaults_and_authored_types_load(tmp_path: Path):
    question = EvaluationQuestion("q", "question", True, frozenset({"p"}), {"p": "reason"})
    assert question.question_type == "unspecified"
    question_file = tmp_path / "questions.jsonl"
    question_file.write_text(
        json.dumps(
            {
                "id": "typed",
                "question": "What?",
                "answerable": True,
                "relevant_passage_ids": ["p"],
                "relevance_reasons": {"p": "reason"},
                "question_type": "exact_configuration",
            }
        ),
        encoding="utf-8",
    )
    typed = load_questions(question_file, {"p"})
    assert typed[0].question_type == "exact_configuration"


def test_empty_and_all_unanswerable_evaluations_report_unavailable_metrics():
    empty = evaluate([], [])
    assert empty["question_count"] == 0
    assert empty["methods"]["bm25"]["mrr"] is None
    assert empty["methods"]["hybrid"]["recall_at_1"] is None

    passage = Passage("p", "d", "doc.md", "unrelated text", 0, "test")
    unanswerable = EvaluationQuestion("u", "missing fact", False, frozenset(), {})
    result = evaluate([passage], [unanswerable])
    assert result["answerable_question_count"] == 0
    assert result["methods"]["bm25"]["mrr"] is None
    assert result["methods"]["token_overlap"]["precision_at_5"] is None


def test_metrics_reject_nonpositive_k_and_evaluator_rejects_invalid_k_values():
    with pytest.raises(ValueError, match="k must be positive"):
        precision_at_k([], set(), 0)
    with pytest.raises(ValueError, match="k must be positive"):
        recall_at_k([], {"p"}, -1)
    with pytest.raises(ValueError, match="positive integers"):
        evaluate([], [], k_values=(1, 0))
