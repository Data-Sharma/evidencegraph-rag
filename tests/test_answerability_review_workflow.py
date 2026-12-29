import csv
import json
import shutil
from pathlib import Path

import pytest

from evidencegraph.answerability_review import (
    ADJUDICATION_FIELDS,
    CLASSIFICATIONS,
    REVIEWER_FIELDS,
    ReviewValidationError,
    calculate_agreement,
    prepare_adjudication,
    validate_adjudication_file,
    validate_review_file,
    write_review_templates,
)

ROOT = Path(__file__).parents[1] / "evaluation" / "answerability_v2"


def _read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _write_rows(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _complete_fixture_review(path: Path, reviewer_id: str, offset: int = 0) -> None:
    """Create temporary validator fixtures, not human-review data."""
    rows = _read_rows(path)
    for index, row in enumerate(rows):
        decision = CLASSIFICATIONS[(index + offset) % len(CLASSIFICATIONS)]
        evidence = [
            line.strip()
            for line in row["relevant_source_text"].splitlines()
            if line.strip() and not line.startswith(("#", "["))
        ]
        if decision == "contradictory" and len(evidence) < 2:
            decision = "ambiguous"
        row["reviewer_id"] = reviewer_id
        row["reviewer_reviewed_on"] = "2026-12-30"
        row["reviewer_answerability_decision"] = decision
        row["reviewer_expected_answer"] = "Temporary unit-test fixture only."
        row["reviewer_rationale"] = "Synthetic temporary data for validator tests."
        row["reviewer_notes"] = ""
        if decision == "unanswerable":
            row["reviewer_evidence_quotes"] = "NONE"
        elif decision == "contradictory":
            row["reviewer_evidence_quotes"] = "\n".join(evidence[:2])
        else:
            row["reviewer_evidence_quotes"] = evidence[0]
    fields = list(rows[0])
    _write_rows(path, fields, rows)


def test_review_templates_are_versioned_blind_and_separately_issued(tmp_path: Path):
    paths = write_review_templates(ROOT, tmp_path / "issued")
    assert len(paths) == 4
    blind, reviewer_a, reviewer_b, adjudication = paths
    rows_a = _read_rows(reviewer_a)
    rows_b = _read_rows(reviewer_b)
    assert _read_rows(blind) == rows_a == rows_b
    assert len(rows_a) == 30
    assert all(row["dataset_version"] == "answerability_v2-pilot-1" for row in rows_a)
    assert all(row["source_manifest_sha256"] for row in rows_a)
    assert all(json.loads(row["source_hashes"]) for row in rows_a)
    assert all(not row[field] for row in rows_a for field in REVIEWER_FIELDS)
    adjudication_row = _read_rows(adjudication)[0]
    assert not any(key.startswith("proposed_") for key in adjudication_row)
    assert all(
        not adjudication_row[field]
        for field in ADJUDICATION_FIELDS
        if field
        not in {
            "dataset_version",
            "source_manifest_sha256",
            "question_id",
            "split",
            "question",
            "source_document_ids",
            "source_hashes",
            "relevant_source_text",
        }
    )


def test_template_replacement_refuses_any_submitted_human_field(tmp_path: Path):
    output_dir = tmp_path / "issued"
    _, reviewer_a, _, _ = write_review_templates(ROOT, output_dir)
    rows = _read_rows(reviewer_a)
    rows[0]["reviewer_notes"] = "Do not replace this submission."
    _write_rows(reviewer_a, list(rows[0]), rows)
    original = reviewer_a.read_bytes()

    with pytest.raises(FileExistsError, match="human response"):
        write_review_templates(ROOT, output_dir, replace_empty=True)

    assert reviewer_a.read_bytes() == original


def test_template_replacement_refuses_noncanonical_submissions(tmp_path: Path):
    output_dir = tmp_path / "issued"
    _, reviewer_a, _, _ = write_review_templates(ROOT, output_dir)
    rows = _read_rows(reviewer_a)
    rows[0]["reviewer_notes"] = "Do not replace this submission."
    _write_rows(reviewer_a, list(rows[0]) + ["unexpected_response"], rows)
    original = reviewer_a.read_bytes()

    with pytest.raises(ReviewValidationError, match="columns do not match"):
        write_review_templates(ROOT, output_dir, replace_empty=True)

    assert reviewer_a.read_bytes() == original


def test_blank_review_is_not_reported_as_completed(tmp_path: Path):
    _, reviewer_a, _, _ = write_review_templates(ROOT, tmp_path / "issued")

    with pytest.raises(ReviewValidationError, match="reviewer_id is missing"):
        validate_review_file(reviewer_a, ROOT)


def test_valid_review_workflow_calculates_agreement_and_preserves_originals(tmp_path: Path):
    _, reviewer_a, reviewer_b, _ = write_review_templates(ROOT, tmp_path / "issued")
    _complete_fixture_review(reviewer_a, "fixture-a")
    _complete_fixture_review(reviewer_b, "fixture-b", offset=1)
    original_a = reviewer_a.read_bytes()
    original_b = reviewer_b.read_bytes()

    agreement = calculate_agreement(reviewer_a, reviewer_b, ROOT)
    assert agreement["question_count"] == 30
    assert 0 < agreement["agreements"] < 30
    assert agreement["percent_agreement"] == round(agreement["agreements"] / 30 * 100, 2)
    assert agreement["cohen_kappa"] is not None

    output = tmp_path / "adjudication.csv"
    prepared = prepare_adjudication(reviewer_a, reviewer_b, output, ROOT)
    assert prepared["output"] == str(output)
    assert output.exists()
    merged = _read_rows(output)
    assert len(merged) == 30
    assert merged[0]["reviewer_a_id"] == "fixture-a"
    assert merged[0]["reviewer_b_id"] == "fixture-b"
    assert all(not row["adjudicator_id"] for row in merged)
    assert reviewer_a.read_bytes() == original_a
    assert reviewer_b.read_bytes() == original_b

    for row in merged:
        row["adjudicator_id"] = "fixture-adjudicator"
        row["adjudicated_on"] = "2026-12-30"
        row["final_answerability_decision"] = row["reviewer_a_answerability_decision"]
        row["final_expected_answer"] = row["reviewer_a_expected_answer"]
        row["final_evidence_quotes"] = row["reviewer_a_evidence_quotes"]
        row["adjudicator_corrections"] = "None; test fixture only."
        row["adjudication_rationale"] = "Synthetic temporary data for validator tests."
    _write_rows(output, list(merged[0]), merged)
    result = validate_adjudication_file(output, reviewer_a, reviewer_b, ROOT)
    assert result["question_count"] == 30
    assert result["adjudicator_id"] == "fixture-adjudicator"


def test_reviewer_validation_rejects_duplicate_ids_and_bad_quotes(tmp_path: Path):
    _, reviewer_a, _, _ = write_review_templates(ROOT, tmp_path / "issued")
    _complete_fixture_review(reviewer_a, "fixture-a")
    rows = _read_rows(reviewer_a)
    rows[-1]["question_id"] = rows[0]["question_id"]
    _write_rows(reviewer_a, list(rows[0]), rows)

    with pytest.raises(ReviewValidationError, match="duplicate question_id"):
        validate_review_file(reviewer_a, ROOT)

    rows = _read_rows(reviewer_a)
    rows[-1]["question_id"] = "test-010"
    rows[0]["reviewer_evidence_quotes"] = "This quotation is not in the source."
    _write_rows(reviewer_a, list(rows[0]), rows)
    with pytest.raises(ReviewValidationError, match="does not match a source document"):
        validate_review_file(reviewer_a, ROOT)


def test_review_validation_detects_stale_document_hash(tmp_path: Path):
    copied_root = tmp_path / "pilot"
    shutil.copytree(ROOT, copied_root)
    _, reviewer_a, _, _ = write_review_templates(copied_root, tmp_path / "issued")
    _complete_fixture_review(reviewer_a, "fixture-a")
    source = copied_root / "documents" / "development" / "storage.md"
    source.write_text(
        source.read_text(encoding="utf-8") + "\nChanged after review.\n", encoding="utf-8"
    )

    with pytest.raises(ValueError, match="source hash mismatch"):
        validate_review_file(reviewer_a, copied_root)


@pytest.mark.parametrize("field", ["dataset_version", "source_manifest_sha256"])
def test_review_validation_rejects_changed_dataset_metadata(tmp_path: Path, field: str):
    _, reviewer_a, _, _ = write_review_templates(ROOT, tmp_path / "issued")
    _complete_fixture_review(reviewer_a, "fixture-a")
    rows = _read_rows(reviewer_a)
    rows[0][field] = "incorrect"
    _write_rows(reviewer_a, list(rows[0]), rows)

    with pytest.raises(ReviewValidationError, match=field):
        validate_review_file(reviewer_a, ROOT)


def test_review_dates_are_iso_formatted_and_may_differ_by_row(tmp_path: Path):
    _, reviewer_a, _, _ = write_review_templates(ROOT, tmp_path / "issued")
    _complete_fixture_review(reviewer_a, "fixture-a")
    rows = _read_rows(reviewer_a)
    rows[1]["reviewer_reviewed_on"] = "2026-12-31"
    _write_rows(reviewer_a, list(rows[0]), rows)
    assert validate_review_file(reviewer_a, ROOT)["question_count"] == 30

    rows[0]["reviewer_reviewed_on"] = "20261230"
    _write_rows(reviewer_a, list(rows[0]), rows)
    with pytest.raises(ReviewValidationError, match="must be YYYY-MM-DD"):
        validate_review_file(reviewer_a, ROOT)
