from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

from .answerability_v2_evaluation import (
    DEFAULT_ROOT,
    _manifest_path,
    _read_jsonl,
    _source_sha256,
    _source_text,
    validate_pilot,
)

CLASSIFICATIONS = (
    "fully_supported",
    "partially_supported",
    "contradictory",
    "ambiguous",
    "unanswerable",
)

STATIC_FIELDS = (
    "dataset_version",
    "source_manifest_sha256",
    "question_id",
    "split",
    "question",
    "source_document_ids",
    "source_hashes",
    "relevant_source_text",
)
REVIEWER_FIELDS = (
    "reviewer_id",
    "reviewer_reviewed_on",
    "reviewer_answerability_decision",
    "reviewer_expected_answer",
    "reviewer_evidence_quotes",
    "reviewer_rationale",
    "reviewer_notes",
)
REVIEW_FIELDS = STATIC_FIELDS + REVIEWER_FIELDS
ADJUDICATOR_FIELDS = (
    "adjudicator_id",
    "adjudicated_on",
    "final_answerability_decision",
    "final_expected_answer",
    "final_evidence_quotes",
    "adjudicator_corrections",
    "adjudication_rationale",
)
ADJUDICATION_FIELDS = (
    STATIC_FIELDS
    + tuple(f"reviewer_a_{field.removeprefix('reviewer_')}" for field in REVIEWER_FIELDS)
    + tuple(f"reviewer_b_{field.removeprefix('reviewer_')}" for field in REVIEWER_FIELDS)
    + ADJUDICATOR_FIELDS
)


class ReviewValidationError(ValueError):
    pass


def _dataset_rows(root: Path) -> tuple[list[dict[str, Any]], dict[str, str], str, str]:
    validate_pilot(root)
    manifest_path = root / "SOURCE_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    dataset_version = manifest.get("dataset_version")
    if not isinstance(dataset_version, str) or not dataset_version:
        raise ReviewValidationError("source manifest must define a dataset_version")

    documents = {item["document_id"]: item for item in manifest["documents"]}
    source_paths = {
        document_id: _manifest_path(root, item["path"]) for document_id, item in documents.items()
    }
    source_texts = {
        document_id: source_path.read_text(encoding="utf-8").strip()
        for document_id, source_path in source_paths.items()
    }
    manifest_hash = _source_sha256(manifest_path)
    rows: list[dict[str, Any]] = []
    for split in ("development", "validation", "test"):
        for record in _read_jsonl(root / split / "questions.jsonl"):
            document_ids = record["source_document_ids"]
            hashes = {doc_id: documents[doc_id]["sha256"] for doc_id in document_ids}
            rows.append(
                {
                    "dataset_version": dataset_version,
                    "source_manifest_sha256": manifest_hash,
                    "question_id": record["id"],
                    "split": split,
                    "question": record["question"],
                    "source_document_ids": json.dumps(document_ids, separators=(",", ":")),
                    "source_hashes": json.dumps(hashes, sort_keys=True, separators=(",", ":")),
                    "relevant_source_text": _source_text(record, source_paths),
                }
            )
    return rows, source_texts, dataset_version, manifest_hash


def _read_csv(path: Path, expected_fields: tuple[str, ...]) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ReviewValidationError(f"{path}: missing or duplicate CSV headers")
        if set(reader.fieldnames) != set(expected_fields):
            raise ReviewValidationError(f"{path}: CSV columns do not match the review schema")
        rows: list[dict[str, str]] = []
        for line_number, row in enumerate(reader, 2):
            if None in row:
                raise ReviewValidationError(f"{path}: extra CSV columns on line {line_number}")
            rows.append({field: (row.get(field) or "") for field in expected_fields})
    return rows


def _write_csv(path: Path, fields: tuple[str, ...], rows: list[dict[str, str]], mode: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open(mode, encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="raise")
        writer.writeheader()
        writer.writerows(rows)


def _ensure_blank_human_fields(paths: list[Path]) -> None:
    for path in paths:
        if not path.exists():
            continue
        fields = ADJUDICATION_FIELDS if path.name == "adjudication_worksheet.csv" else REVIEW_FIELDS
        rows = _read_csv(path, fields)
        human_fields = tuple(field for field in fields if field not in STATIC_FIELDS)
        for line_number, row in enumerate(rows, 2):
            for field in human_fields:
                if row[field].strip():
                    raise FileExistsError(
                        f"refusing to replace {path}: human response in "
                        f"{field} on line {line_number}"
                    )


def write_review_templates(
    root: Path = DEFAULT_ROOT,
    output_dir: Path | None = None,
    *,
    replace_empty: bool = False,
) -> tuple[Path, Path, Path, Path]:
    destination = output_dir or root / "review"
    paths = (
        destination / "independent_annotation.csv",
        destination / "reviewer_1.csv",
        destination / "reviewer_2.csv",
        destination / "adjudication_worksheet.csv",
    )
    existing = [path for path in paths if path.exists()]
    if existing and not replace_empty:
        raise FileExistsError(
            "review output already exists; choose a new directory or explicitly "
            "replace only templates with blank human-response fields"
        )
    if existing:
        _ensure_blank_human_fields(existing)

    dataset_rows, _, _, _ = _dataset_rows(root)
    reviewer_rows = [{**row, **dict.fromkeys(REVIEWER_FIELDS, "")} for row in dataset_rows]
    adjudication_rows = [
        {
            **row,
            **{field: "" for field in ADJUDICATION_FIELDS if field not in STATIC_FIELDS},
        }
        for row in dataset_rows
    ]
    mode = "w" if replace_empty else "x"
    for path in paths[:3]:
        _write_csv(path, REVIEW_FIELDS, reviewer_rows, mode)
    _write_csv(paths[3], ADJUDICATION_FIELDS, adjudication_rows, mode)
    return paths


def _errors_text(path: Path, errors: list[str]) -> str:
    shown = errors[:20]
    suffix = f"; and {len(errors) - len(shown)} more" if len(errors) > len(shown) else ""
    return f"{path}: " + "; ".join(shown) + suffix


def _validate_static_rows(
    path: Path,
    rows: list[dict[str, str]],
    expected_rows: list[dict[str, Any]],
) -> tuple[dict[str, dict[str, str]], list[str]]:
    errors: list[str] = []
    expected_by_id = {row["question_id"]: row for row in expected_rows}
    actual_by_id: dict[str, dict[str, str]] = {}
    for line_number, row in enumerate(rows, 2):
        question_id = row["question_id"].strip()
        if question_id in actual_by_id:
            errors.append(f"duplicate question_id {question_id!r} on line {line_number}")
            continue
        actual_by_id[question_id] = row
        expected = expected_by_id.get(question_id)
        if expected is None:
            errors.append(f"unknown question_id {question_id!r} on line {line_number}")
            continue
        for field in STATIC_FIELDS:
            if row[field] != expected[field]:
                errors.append(f"{question_id}: {field} does not match the current dataset")
    for question_id in expected_by_id.keys() - actual_by_id.keys():
        errors.append(f"missing question_id {question_id!r}")
    return actual_by_id, errors


def _validate_quotes(
    question_id: str,
    classification: str,
    value: str,
    source_texts: dict[str, str],
    document_ids: list[str],
) -> list[str]:
    errors: list[str] = []
    quotes = [line.strip() for line in value.splitlines() if line.strip()]
    if not quotes:
        return [f"{question_id}: evidence quotation is required (use NONE only when unanswerable)"]
    if quotes == ["NONE"]:
        if classification != "unanswerable":
            errors.append(f"{question_id}: NONE evidence is allowed only for unanswerable")
        return errors
    if "NONE" in quotes:
        errors.append(f"{question_id}: NONE cannot be combined with evidence quotations")
    if classification == "contradictory" and len(quotes) < 2:
        errors.append(f"{question_id}: contradictory decisions require both conflicting quotes")
    corpus = [source_texts[doc_id] for doc_id in document_ids]
    for quote in quotes:
        if quote != "NONE" and not any(quote in text for text in corpus):
            errors.append(f"{question_id}: evidence quotation does not match a source document")
    return errors


def validate_review_file(path: Path, root: Path = DEFAULT_ROOT) -> dict[str, Any]:
    expected_rows, source_texts, dataset_version, manifest_hash = _dataset_rows(root)
    rows = _read_csv(path, REVIEW_FIELDS)
    actual_by_id, errors = _validate_static_rows(path, rows, expected_rows)
    reviewer_ids: set[str] = set()
    expected_by_id = {row["question_id"]: row for row in expected_rows}

    for question_id, row in actual_by_id.items():
        reviewer_id = row["reviewer_id"].strip()
        reviewed_on = row["reviewer_reviewed_on"].strip()
        if not reviewer_id:
            errors.append(f"{question_id}: reviewer_id is missing")
        else:
            reviewer_ids.add(reviewer_id)
        if not reviewed_on:
            errors.append(f"{question_id}: reviewer_reviewed_on is missing")
        else:
            try:
                parsed_date = date.fromisoformat(reviewed_on)
                if parsed_date.isoformat() != reviewed_on:
                    raise ValueError
            except ValueError:
                errors.append(f"{question_id}: reviewer_reviewed_on must be YYYY-MM-DD")

        classification = row["reviewer_answerability_decision"].strip()
        if classification not in CLASSIFICATIONS:
            errors.append(f"{question_id}: invalid or missing answerability classification")
        if not row["reviewer_expected_answer"].strip():
            errors.append(f"{question_id}: reviewer_expected_answer is missing")
        if not row["reviewer_rationale"].strip():
            errors.append(f"{question_id}: reviewer_rationale is missing")
        expected = expected_by_id.get(question_id)
        if expected is not None:
            document_ids = json.loads(expected["source_document_ids"])
            errors.extend(
                _validate_quotes(
                    question_id,
                    classification,
                    row["reviewer_evidence_quotes"],
                    source_texts,
                    document_ids,
                )
            )
    if len(reviewer_ids) > 1:
        errors.append("reviewer_id must be identical across all rows")
    if errors:
        raise ReviewValidationError(_errors_text(path, errors))
    return {
        "dataset_version": dataset_version,
        "source_manifest_sha256": manifest_hash,
        "reviewer_id": next(iter(reviewer_ids)),
        "question_count": len(rows),
    }


def _review_rows_by_id(path: Path) -> dict[str, dict[str, str]]:
    return {row["question_id"]: row for row in _read_csv(path, REVIEW_FIELDS)}


def calculate_agreement(
    reviewer_a: Path, reviewer_b: Path, root: Path = DEFAULT_ROOT
) -> dict[str, Any]:
    metadata_a = validate_review_file(reviewer_a, root)
    metadata_b = validate_review_file(reviewer_b, root)
    if metadata_a["reviewer_id"] == metadata_b["reviewer_id"]:
        raise ReviewValidationError("reviewer files must have distinct reviewer_id values")
    rows_a = _review_rows_by_id(reviewer_a)
    rows_b = _review_rows_by_id(reviewer_b)
    decisions_a = [rows_a[key]["reviewer_answerability_decision"] for key in sorted(rows_a)]
    decisions_b = [rows_b[key]["reviewer_answerability_decision"] for key in sorted(rows_a)]
    count = len(decisions_a)
    agreed = sum(left == right for left, right in zip(decisions_a, decisions_b, strict=True))
    counts_a = Counter(decisions_a)
    counts_b = Counter(decisions_b)
    observed = agreed / count
    expected = sum(counts_a[label] * counts_b[label] for label in CLASSIFICATIONS) / (count**2)
    kappa = (observed - expected) / (1 - expected) if expected < 1 else None
    return {
        "dataset_version": metadata_a["dataset_version"],
        "source_manifest_sha256": metadata_a["source_manifest_sha256"],
        "reviewer_a_id": metadata_a["reviewer_id"],
        "reviewer_b_id": metadata_b["reviewer_id"],
        "question_count": count,
        "agreements": agreed,
        "percent_agreement": round(100 * observed, 2),
        "cohen_kappa": round(kappa, 4) if kappa is not None else None,
        "reviewer_a_class_counts": {label: counts_a[label] for label in CLASSIFICATIONS},
        "reviewer_b_class_counts": {label: counts_b[label] for label in CLASSIFICATIONS},
    }


def prepare_adjudication(
    reviewer_a: Path,
    reviewer_b: Path,
    output: Path,
    root: Path = DEFAULT_ROOT,
) -> dict[str, Any]:
    agreement = calculate_agreement(reviewer_a, reviewer_b, root)
    if output.exists():
        raise FileExistsError(f"refusing to overwrite adjudication file: {output}")
    rows_a = _review_rows_by_id(reviewer_a)
    rows_b = _review_rows_by_id(reviewer_b)
    ordered_ids = [row["question_id"] for row in _expected_dataset_rows(root)]
    adjudication_rows: list[dict[str, str]] = []
    for question_id in ordered_ids:
        row_a = rows_a[question_id]
        row_b = rows_b[question_id]
        row: dict[str, str] = {field: row_a[field] for field in STATIC_FIELDS}
        for prefix, reviewer_row in (("reviewer_a_", row_a), ("reviewer_b_", row_b)):
            for field in REVIEWER_FIELDS:
                if field == "reviewer_id":
                    target = f"{prefix}id"
                elif field == "reviewer_reviewed_on":
                    target = f"{prefix}reviewed_on"
                else:
                    target = f"{prefix}{field.removeprefix('reviewer_')}"
                row[target] = reviewer_row[field]
        row.update(dict.fromkeys(ADJUDICATOR_FIELDS, ""))
        adjudication_rows.append(row)
    _write_csv(output, ADJUDICATION_FIELDS, adjudication_rows, "x")
    return {"output": str(output), "agreement": agreement}


def _expected_dataset_rows(root: Path) -> list[dict[str, Any]]:
    rows, _, _, _ = _dataset_rows(root)
    return rows


def validate_adjudication_file(
    path: Path,
    reviewer_a: Path,
    reviewer_b: Path,
    root: Path = DEFAULT_ROOT,
) -> dict[str, Any]:
    agreement = calculate_agreement(reviewer_a, reviewer_b, root)
    expected_rows = _expected_dataset_rows(root)
    rows = _read_csv(path, ADJUDICATION_FIELDS)
    actual_by_id, errors = _validate_static_rows(path, rows, expected_rows)
    original_a = _review_rows_by_id(reviewer_a)
    original_b = _review_rows_by_id(reviewer_b)
    adjudicator_ids: set[str] = set()

    for question_id, row in actual_by_id.items():
        for prefix, original in (
            ("reviewer_a_", original_a[question_id]),
            ("reviewer_b_", original_b[question_id]),
        ):
            for field in REVIEWER_FIELDS:
                suffix = (
                    "id"
                    if field == "reviewer_id"
                    else "reviewed_on"
                    if field == "reviewer_reviewed_on"
                    else field.removeprefix("reviewer_")
                )
                if row[f"{prefix}{suffix}"] != original[field]:
                    errors.append(f"{question_id}: {prefix}{suffix} differs from original review")

        adjudicator_id = row["adjudicator_id"].strip()
        adjudicated_on = row["adjudicated_on"].strip()
        if not adjudicator_id:
            errors.append(f"{question_id}: adjudicator_id is missing")
        else:
            adjudicator_ids.add(adjudicator_id)
        if not adjudicated_on:
            errors.append(f"{question_id}: adjudicated_on is missing")
        else:
            try:
                parsed_date = date.fromisoformat(adjudicated_on)
                if parsed_date.isoformat() != adjudicated_on:
                    raise ValueError
            except ValueError:
                errors.append(f"{question_id}: adjudicated_on must be YYYY-MM-DD")
        classification = row["final_answerability_decision"].strip()
        if classification not in CLASSIFICATIONS:
            errors.append(f"{question_id}: invalid or missing final decision")
        if not row["final_expected_answer"].strip():
            errors.append(f"{question_id}: final_expected_answer is missing")
        if not row["adjudicator_corrections"].strip():
            errors.append(f"{question_id}: adjudicator_corrections is missing")
        if not row["adjudication_rationale"].strip():
            errors.append(f"{question_id}: adjudication_rationale is missing")
        expected = next(
            (item for item in expected_rows if item["question_id"] == question_id), None
        )
        if expected is not None:
            errors.extend(
                _validate_quotes(
                    question_id,
                    classification,
                    row["final_evidence_quotes"],
                    _source_text_map(root, expected),
                    json.loads(expected["source_document_ids"]),
                )
            )
    if len(adjudicator_ids) > 1:
        errors.append("adjudicator_id must be identical across all rows")
    if errors:
        raise ReviewValidationError(_errors_text(path, errors))
    return {
        "dataset_version": agreement["dataset_version"],
        "question_count": len(rows),
        "reviewer_a_id": agreement["reviewer_a_id"],
        "reviewer_b_id": agreement["reviewer_b_id"],
        "adjudicator_id": next(iter(adjudicator_ids)),
    }


def _source_text_map(root: Path, record: dict[str, Any]) -> dict[str, str]:
    manifest = json.loads((root / "SOURCE_MANIFEST.json").read_text(encoding="utf-8"))
    items = {item["document_id"]: item for item in manifest["documents"]}
    return {
        document_id: _manifest_path(root, items[document_id]["path"])
        .read_text(encoding="utf-8")
        .strip()
        for document_id in json.loads(record["source_document_ids"])
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Validate and adjudicate human answerability reviews"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate", help="validate a completed reviewer CSV")
    validate_parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    validate_parser.add_argument("--reviewer-file", type=Path, required=True)

    agreement_parser = subparsers.add_parser(
        "agreement", help="calculate agreement from two validated completed reviews"
    )
    agreement_parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    agreement_parser.add_argument("--reviewer-a", type=Path, required=True)
    agreement_parser.add_argument("--reviewer-b", type=Path, required=True)

    adjudicate_parser = subparsers.add_parser(
        "prepare-adjudication", help="merge two completed reviews without changing either"
    )
    adjudicate_parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    adjudicate_parser.add_argument("--reviewer-a", type=Path, required=True)
    adjudicate_parser.add_argument("--reviewer-b", type=Path, required=True)
    adjudicate_parser.add_argument("--output", type=Path, required=True)

    validate_adjudication_parser = subparsers.add_parser(
        "validate-adjudication", help="validate a completed adjudication CSV"
    )
    validate_adjudication_parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    validate_adjudication_parser.add_argument("--file", type=Path, required=True)
    validate_adjudication_parser.add_argument("--reviewer-a", type=Path, required=True)
    validate_adjudication_parser.add_argument("--reviewer-b", type=Path, required=True)

    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            result = validate_review_file(args.reviewer_file, args.root)
        elif args.command == "agreement":
            result = calculate_agreement(args.reviewer_a, args.reviewer_b, args.root)
        elif args.command == "prepare-adjudication":
            result = prepare_adjudication(args.reviewer_a, args.reviewer_b, args.output, args.root)
        else:
            result = validate_adjudication_file(
                args.file, args.reviewer_a, args.reviewer_b, args.root
            )
    except (FileExistsError, FileNotFoundError, ReviewValidationError) as exc:
        parser.error(str(exc))
    sys.stdout.write(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
