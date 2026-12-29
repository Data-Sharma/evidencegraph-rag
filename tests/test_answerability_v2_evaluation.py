import csv
import json
import shutil
import sys
from pathlib import Path

import pytest

from evidencegraph.answerability_v2_evaluation import (
    _extractive_candidate,
    evaluate_pilot,
    main,
    validate_pilot,
    write_review_worksheets,
)
from evidencegraph.embeddings import EmbeddingConfig, SentenceTransformersEncoder
from evidencegraph.models import Passage, RetrievalResult

ROOT = Path(__file__).parents[1] / "evaluation" / "answerability_v2"


def test_pilot_hashes_spans_and_split_isolation_validate():
    summary = validate_pilot(ROOT)

    assert summary["question_count"] == 30
    assert summary["split_counts"] == {"development": 10, "validation": 10, "test": 10}
    assert summary["provisional_annotations"] == 30
    assert summary["independently_reviewed_annotations"] == 0


def test_evaluator_compares_development_and_validation_without_test():
    result = evaluate_pilot(ROOT)

    assert set(result["splits"]) == {"development", "validation"}
    assert result["configuration"]["test_split_used"] is False
    assert result["splits"]["development"]["question_count"] == 10
    assert result["splits"]["validation"]["question_count"] == 10
    assert result["coverage_risk"]["status"] == "not_available"


def test_evaluator_does_not_read_reserved_test_questions(tmp_path: Path):
    copied_root = tmp_path / "pilot"
    shutil.copytree(ROOT, copied_root)
    test_questions = copied_root / "test" / "questions.jsonl"
    test_questions.write_text("test data intentionally unavailable\n", encoding="utf-8")

    result = evaluate_pilot(copied_root)

    assert set(result["splits"]) == {"development", "validation"}
    assert result["configuration"]["test_split_used"] is False


def test_evaluator_rejects_test_split():
    with pytest.raises(ValueError, match="test is reserved"):
        evaluate_pilot(ROOT, ("test",))


def test_semantic_calibration_uses_validation_without_test_or_model_download():
    class ConstantModel:
        def get_embedding_dimension(self) -> int:
            return 384

        def encode(self, texts: list[str], **_kwargs: object) -> list[list[float]]:
            return [[1.0, *([0.0] * 383)] for _ in texts]

    encoder = SentenceTransformersEncoder(
        EmbeddingConfig(device="cpu"),
        model_factory=lambda *_args, **_kwargs: ConstantModel(),
    )
    result = evaluate_pilot(ROOT, semantic_encoder=encoder)

    assert result["semantic_calibration"]["threshold_selected_on"] == "validation"
    assert result["configuration"]["test_split_used"] is False
    assert result["semantic_calibration"]["splits"]["validation"]["answerable_count"] == 5


def test_review_worksheet_generator_writes_blind_and_adjudication_copies(tmp_path: Path):
    output_dir = tmp_path / "issued-review-files"

    blind_path, reviewer_one_path, reviewer_two_path, adjudication_path = write_review_worksheets(
        ROOT, output_dir
    )

    assert all(
        path.exists()
        for path in (blind_path, reviewer_one_path, reviewer_two_path, adjudication_path)
    )
    with blind_path.open(encoding="utf-8-sig", newline="") as handle:
        blind = list(csv.DictReader(handle))
    with reviewer_one_path.open(encoding="utf-8-sig", newline="") as handle:
        reviewer_one = list(csv.DictReader(handle))
    with reviewer_two_path.open(encoding="utf-8-sig", newline="") as handle:
        reviewer_two = list(csv.DictReader(handle))
    with adjudication_path.open(encoding="utf-8-sig", newline="") as handle:
        adjudication = list(csv.DictReader(handle))
    assert len(blind) == len(reviewer_one) == len(reviewer_two) == len(adjudication) == 30
    assert "proposed_answerability" not in blind[0]
    assert "proposed_answerability" not in adjudication[0]
    assert reviewer_one == reviewer_two
    assert all(not row["reviewer_id"] for row in reviewer_one)
    assert all(not row["reviewer_answerability_decision"] for row in reviewer_one)
    assert all(not row["adjudicator_id"] for row in adjudication)


def test_source_manifest_detects_document_changes(tmp_path: Path):
    copied_root = tmp_path / "pilot"
    shutil.copytree(ROOT, copied_root)
    source = copied_root / "documents" / "development" / "storage.md"
    source.write_text(source.read_text(encoding="utf-8") + "\nChanged.\n", encoding="utf-8")

    with pytest.raises(ValueError, match="source hash mismatch"):
        validate_pilot(copied_root)


def test_source_manifest_hash_is_independent_of_line_endings(tmp_path: Path):
    copied_root = tmp_path / "pilot"
    shutil.copytree(ROOT, copied_root)
    source = copied_root / "documents" / "development" / "storage.md"
    source_text = source.read_text(encoding="utf-8")
    source_text = source_text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\r\n")
    source.write_bytes(source_text.encode("utf-8"))
    assert b"\r\n" in source.read_bytes()

    summary = validate_pilot(copied_root)

    assert summary["question_count"] == 30


def test_semantic_calibration_requires_validation_split():
    class ConstantModel:
        def get_embedding_dimension(self) -> int:
            return 384

        def encode(self, texts: list[str], **_kwargs: object) -> list[list[float]]:
            return [[1.0, *([0.0] * 383)] for _ in texts]

    encoder = SentenceTransformersEncoder(
        EmbeddingConfig(device="cpu"),
        model_factory=lambda *_args, **_kwargs: ConstantModel(),
    )
    with pytest.raises(ValueError, match="requires the validation split"):
        evaluate_pilot(ROOT, ("development",), semantic_encoder=encoder)


def test_cli_validate_only_writes_new_output_and_refuses_overwrite(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    output = tmp_path / "pilot-summary.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "answerability-v2-evaluation",
            "--root",
            str(ROOT),
            "--validate-only",
            "--output",
            str(output),
        ],
    )

    main()
    capsys.readouterr()
    original = output.read_text(encoding="utf-8")
    assert json.loads(original)["question_count"] == 30

    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 2
    assert output.read_text(encoding="utf-8") == original


def test_cli_rejects_reserved_test_split(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(
        sys,
        "argv",
        ["answerability-v2-evaluation", "--split", "test"],
    )

    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 2


def test_extractive_candidate_requires_numeric_answer_shape():
    passage = Passage(
        "p1", "d1", "facts.md", "The worker retries a failed job three times.", 0, "v1"
    )
    result = RetrievalResult(passage, 1.0, "hybrid", 1)

    assert _extractive_candidate("How many times does the worker retry?", [result]) is not None
    passage_without_number = Passage(
        "p2", "d1", "facts.md", "The worker retries failed jobs.", 0, "v1"
    )
    result_without_number = RetrievalResult(passage_without_number, 1.0, "hybrid", 1)
    assert (
        _extractive_candidate("How many times does the worker retry?", [result_without_number])
        is None
    )


def test_review_templates_keep_human_fields_blank_and_blind_sheet_unbiased():
    blind_path = ROOT / "review" / "independent_annotation.csv"
    reviewer_paths = [ROOT / "review" / "reviewer_1.csv", ROOT / "review" / "reviewer_2.csv"]
    adjudication_path = ROOT / "review" / "adjudication_worksheet.csv"
    blind_sheets = []
    for path in [blind_path, *reviewer_paths]:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            blind_sheets.append(list(csv.DictReader(handle)))
    with adjudication_path.open(encoding="utf-8-sig", newline="") as handle:
        adjudication = list(csv.DictReader(handle))

    assert all(len(sheet) == 30 for sheet in blind_sheets)
    assert len(adjudication) == 30
    assert all("proposed_answerability" not in sheet[0] for sheet in blind_sheets)
    assert "proposed_answer" not in adjudication[0]
    for sheet in blind_sheets:
        for row in sheet:
            assert row["reviewer_id"] == ""
            assert row["reviewer_reviewed_on"] == ""
            assert row["reviewer_answerability_decision"] == ""
            assert row["reviewer_expected_answer"] == ""
            assert row["reviewer_evidence_quotes"] == ""
            assert row["reviewer_rationale"] == ""
            assert row["reviewer_notes"] == ""
            assert row["relevant_source_text"]
    for row in adjudication:
        assert row["adjudicator_id"] == ""
        assert row["final_answerability_decision"] == ""
        assert row["adjudication_rationale"] == ""
        assert row["relevant_source_text"]
        assert row["reviewer_a_answerability_decision"] == ""
        assert row["reviewer_b_answerability_decision"] == ""
