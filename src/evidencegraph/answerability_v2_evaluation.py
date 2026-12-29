from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from .answerability import OfflineAnswerabilityVerifier
from .embeddings import EmbeddingConfig, SentenceTransformersEncoder, cosine_similarity
from .evaluation import load_passages
from .models import RetrievalResult
from .retrieval import Retriever
from .text import tokenize

DEFAULT_ROOT = Path("evaluation/answerability_v2")
DEFAULT_TOP_K = 6
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_NUMBER_RE = re.compile(r"\b\d+(?:\.\d+)?(?:%|ms|s|m|h|d)?\b", re.IGNORECASE)
_NUMBER_WORDS = {
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "first",
    "second",
    "third",
}
_NUMERIC_QUESTION_RE = re.compile(
    r"\b(?:how many|how much|how long|how often|what (?:time|date|year|percentage|rate))\b",
    re.IGNORECASE,
)
_EXTRACTIVE_STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "been",
    "before",
    "both",
    "but",
    "by",
    "can",
    "could",
    "does",
    "for",
    "from",
    "has",
    "have",
    "how",
    "in",
    "into",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "this",
    "to",
    "was",
    "were",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "with",
}
_EXPECTED_LABELS = {
    "fully_supported",
    "partially_supported",
    "contradictory",
    "ambiguous",
    "unanswerable",
}
_CATEGORIES = {
    "direct",
    "numerical_temporal",
    "paraphrase",
    "multi_passage",
    "partially_answerable",
    "unanswerable",
    "contradictory",
    "ambiguous",
    "negation",
    "misleading_overlap",
}


def _manifest_path(root: Path, relative_path: str) -> Path:
    parts = relative_path.replace("\\", "/").split("/")
    return root.joinpath(*parts).resolve()


def _source_sha256(path: Path) -> str:
    source = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(source).hexdigest()


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON in {path} line {line_number}") from exc
        if not isinstance(record, dict):
            raise TypeError(f"record in {path} line {line_number} must be an object")
        records.append(record)
    return records


def validate_pilot(
    root: Path = DEFAULT_ROOT,
    splits: tuple[str, ...] = ("development", "validation", "test"),
) -> dict[str, Any]:
    if not splits or any(split not in {"development", "validation", "test"} for split in splits):
        raise ValueError("validation splits must be development, validation, or test")
    manifest_path = root / "SOURCE_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    documents: dict[str, dict[str, Any]] = {}
    resolved_paths: dict[str, Path] = {}
    for item in manifest["documents"]:
        document_id = item["document_id"]
        if document_id in documents:
            raise ValueError(f"duplicate source document ID: {document_id}")
        source_path = _manifest_path(root, item["path"])
        if not source_path.is_relative_to(root.resolve()):
            raise ValueError(f"source document path escapes dataset root: {item['path']}")
        documents[document_id] = item
        if item["split"] in splits:
            actual_hash = _source_sha256(source_path)
            if actual_hash != item["sha256"]:
                raise ValueError(f"source hash mismatch for {document_id}")
            resolved_paths[document_id] = source_path

    all_records: list[dict[str, Any]] = []
    question_ids: set[str] = set()
    normalized_questions: set[str] = set()
    category_counts: dict[str, Counter[str]] = {}
    split_document_ids: dict[str, set[str]] = {}
    for split in splits:
        records = _read_jsonl(root / split / "questions.jsonl")
        if len(records) != 10:
            raise ValueError(f"{split} must contain exactly 10 questions")
        category_counts[split] = Counter()
        split_document_ids[split] = set()
        for record in records:
            question_id = record.get("id")
            if not isinstance(question_id, str) or not question_id or question_id in question_ids:
                raise ValueError(f"missing or duplicate question ID in {split}")
            question_ids.add(question_id)
            question = record.get("question")
            if not isinstance(question, str) or not question.strip():
                raise ValueError(f"empty question in record {question_id}")
            normalized = " ".join(question.casefold().split())
            if normalized in normalized_questions:
                raise ValueError(f"duplicate normalized question: {question_id}")
            normalized_questions.add(normalized)
            if record.get("split") != split:
                raise ValueError(f"split mismatch for {question_id}")
            category = record.get("category")
            if category not in _CATEGORIES:
                raise ValueError(f"unknown category for {question_id}: {category}")
            category_counts[split][category] += 1
            answerability = record.get("expected_answerability")
            if answerability not in _EXPECTED_LABELS:
                raise ValueError(f"unknown answerability label for {question_id}")
            if record.get("expected_abstention") != (answerability != "fully_supported"):
                raise ValueError(f"abstention label disagrees with answerability for {question_id}")
            annotation = record.get("annotation", {})
            if (
                annotation.get("review_status") != "provisional"
                or annotation.get("adjudication_status") != "not_adjudicated"
            ):
                raise ValueError(f"pilot annotation must remain provisional: {question_id}")
            source_ids = record.get("source_document_ids")
            if not isinstance(source_ids, list) or not source_ids:
                raise ValueError(f"missing source documents for {question_id}")
            if len(source_ids) != len(set(source_ids)):
                raise ValueError(f"duplicate source document reference for {question_id}")
            for document_id in source_ids:
                if document_id not in documents:
                    raise ValueError(f"unknown source document {document_id} in {question_id}")
                if documents[document_id]["split"] != split:
                    raise ValueError(f"document split mismatch for {question_id}: {document_id}")
                split_document_ids[split].add(document_id)
            evidence_spans = record.get("evidence_spans")
            if not isinstance(evidence_spans, list) or not evidence_spans:
                raise ValueError(f"missing evidence spans for {question_id}")
            supporting_documents: set[str] = set()
            for span in evidence_spans:
                document_id = span.get("document_id")
                if document_id not in source_ids:
                    raise ValueError(f"span document not declared by {question_id}")
                if span.get("role") not in {"support", "contradiction", "context"}:
                    raise ValueError(f"invalid evidence role in {question_id}")
                if span["quote"] not in resolved_paths[document_id].read_text(encoding="utf-8"):
                    raise ValueError(f"evidence quote does not resolve in {document_id}")
                if span["role"] == "support":
                    supporting_documents.add(document_id)
            if category == "multi_passage" and len(supporting_documents) < 2:
                raise ValueError(f"multi-passage item lacks multi-document support: {question_id}")
            if category_counts[split][category] > 1:
                raise ValueError(f"category repeated in split {split}: {category}")
            all_records.append(record)
        if set(category_counts[split]) != _CATEGORIES:
            raise ValueError(f"{split} must include every pilot category")

    split_pairs = (
        ("development", "validation"),
        ("development", "test"),
        ("validation", "test"),
    )
    for left, right in split_pairs:
        if left not in split_document_ids or right not in split_document_ids:
            continue
        overlap = split_document_ids[left] & split_document_ids[right]
        if overlap:
            raise ValueError(f"source document leakage across {left}/{right}: {sorted(overlap)}")
    return {
        "question_count": len(all_records),
        "split_counts": {split: 10 for split in splits},
        "category_counts": {split: dict(counts) for split, counts in category_counts.items()},
        "provisional_annotations": sum(
            record["annotation"]["review_status"] == "provisional" for record in all_records
        ),
        "independently_reviewed_annotations": sum(
            record["annotation"]["review_status"] == "independently_reviewed"
            for record in all_records
        ),
    }


def write_review_worksheets(root: Path = DEFAULT_ROOT) -> tuple[Path, Path]:
    validate_pilot(root)
    manifest = json.loads((root / "SOURCE_MANIFEST.json").read_text(encoding="utf-8"))
    source_paths = {
        item["document_id"]: _manifest_path(root, item["path"]) for item in manifest["documents"]
    }
    records = [
        record
        for split in ("development", "validation", "test")
        for record in _read_jsonl(root / split / "questions.jsonl")
    ]
    review_dir = root / "review"
    review_dir.mkdir(parents=True, exist_ok=True)
    blind_path = review_dir / "independent_annotation.csv"
    adjudication_path = review_dir / "adjudication_worksheet.csv"
    blind_fields = (
        "question_id",
        "split",
        "question",
        "relevant_source_text",
        "reviewer_answerability_decision",
        "reviewer_correction",
        "reviewer_notes",
    )
    adjudication_fields = (
        "question_id",
        "split",
        "question",
        "relevant_source_text",
        "proposed_answerability",
        "proposed_answer",
        "proposed_evidence_spans",
        "reviewer_answerability_decision",
        "reviewer_correction",
        "reviewer_notes",
    )
    with blind_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=blind_fields)
        writer.writeheader()
        for record in records:
            writer.writerow(
                {
                    "question_id": record["id"],
                    "split": record["split"],
                    "question": record["question"],
                    "relevant_source_text": _source_text(record, source_paths),
                    "reviewer_answerability_decision": "",
                    "reviewer_correction": "",
                    "reviewer_notes": "",
                }
            )
    with adjudication_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=adjudication_fields)
        writer.writeheader()
        for record in records:
            writer.writerow(
                {
                    "question_id": record["id"],
                    "split": record["split"],
                    "question": record["question"],
                    "relevant_source_text": _source_text(record, source_paths),
                    "proposed_answerability": record["expected_answerability"],
                    "proposed_answer": record["expected_answer"] or "",
                    "proposed_evidence_spans": json.dumps(record["evidence_spans"]),
                    "reviewer_answerability_decision": "",
                    "reviewer_correction": "",
                    "reviewer_notes": "",
                }
            )
    return blind_path, adjudication_path


def _source_text(record: dict[str, Any], source_paths: dict[str, Path]) -> str:
    return "\n\n".join(
        f"[{document_id}]\n{source_paths[document_id].read_text(encoding='utf-8').strip()}"
        for document_id in record["source_document_ids"]
    )


def _record_relevant_passage_ids(
    record: dict[str, Any], passage_by_document: dict[str, list[Any]]
) -> set[str]:
    expected: set[str] = set()
    for span in record["evidence_spans"]:
        if span["role"] not in {"support", "contradiction"}:
            continue
        matches = [
            passage.id
            for passage in passage_by_document[span["document_id"]]
            if span["quote"] in passage.text
        ]
        if not matches:
            raise ValueError(f"evidence span does not map to a passage for {record['id']}")
        expected.update(matches)
    return expected


def _metrics(records: list[dict[str, Any]], abstentions: dict[str, bool]) -> dict[str, Any]:
    tp = sum(record["expected_abstention"] and abstentions[record["id"]] for record in records)
    fp = sum(not record["expected_abstention"] and abstentions[record["id"]] for record in records)
    tn = sum(
        not record["expected_abstention"] and not abstentions[record["id"]] for record in records
    )
    fn = sum(record["expected_abstention"] and not abstentions[record["id"]] for record in records)
    answerable = tn + fp
    predicted_answers = sum(not abstentions[record["id"]] for record in records)

    def ratio(numerator: int, denominator: int) -> float | None:
        return numerator / denominator if denominator else None

    def wilson(successes: int, total: int) -> list[float] | None:
        if total == 0:
            return None
        z = 1.96
        proportion = successes / total
        denominator = 1 + z**2 / total
        center = (proportion + z**2 / (2 * total)) / denominator
        margin = (
            z
            * ((proportion * (1 - proportion) / total + z**2 / (4 * total**2)) ** 0.5)
            / denominator
        )
        return [max(0.0, center - margin), min(1.0, center + margin)]

    return {
        "confusion_matrix_abstention_positive": {
            "tp": tp,
            "fp": fp,
            "tn": tn,
            "fn": fn,
        },
        "abstention_precision": ratio(tp, tp + fp),
        "abstention_precision_wilson_95_ci": wilson(tp, tp + fp),
        "abstention_recall": ratio(tp, tp + fn),
        "abstention_recall_wilson_95_ci": wilson(tp, tp + fn),
        "abstention_f1": ratio(2 * tp, 2 * tp + fp + fn),
        "false_abstention_rate": ratio(fp, answerable),
        "overall_answer_coverage": ratio(predicted_answers, len(records)),
        "answerable_question_coverage": ratio(tn, answerable),
        "unanswerable_count": tp + fn,
        "answerable_count": answerable,
    }


def _content_terms(text: str) -> set[str]:
    return set(tokenize(text)) - _EXTRACTIVE_STOP_WORDS


def _sentences(results: Iterable[RetrievalResult]) -> list[tuple[str, str]]:
    sentences: list[tuple[str, str]] = []
    for result in results:
        split = [
            sentence.strip()
            for sentence in _SENTENCE_RE.split(result.passage.text)
            if sentence.strip()
        ]
        sentences.extend((result.passage.id, sentence) for sentence in split)
    return sentences


def _extractive_candidate(question: str, results: list[RetrievalResult]) -> str | None:
    question_terms = _content_terms(question)
    if not question_terms:
        return None
    numeric_required = bool(_NUMERIC_QUESTION_RE.search(question))
    candidates: list[tuple[float, str, str]] = []
    for passage_id, sentence in _sentences(results):
        sentence_terms = _content_terms(sentence)
        overlap = question_terms & sentence_terms
        if not overlap:
            continue
        if numeric_required and not (
            _NUMBER_RE.search(sentence) or sentence_terms.intersection(_NUMBER_WORDS)
        ):
            continue
        precision = len(overlap) / len(question_terms)
        recall = len(overlap) / len(sentence_terms) if sentence_terms else 0.0
        score = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        candidates.append((score, passage_id, sentence))
    if not candidates:
        return None
    score, _passage_id, sentence = min(candidates, key=lambda item: (-item[0], item[1], item[2]))
    return sentence if score >= 0.2 else None


def _threshold_curve(
    records: list[dict[str, Any]], scores: dict[str, float]
) -> list[dict[str, Any]]:
    thresholds = sorted({0.0, 1.0, *scores.values()})
    points = []
    for threshold in thresholds:
        decisions = {record["id"]: scores[record["id"]] < threshold for record in records}
        points.append({"threshold": threshold, **_metrics(records, decisions)})
    return points


def _select_threshold(points: list[dict[str, Any]]) -> float:
    candidates = [
        point
        for point in points
        if point["abstention_f1"] is not None and point["answerable_question_coverage"] is not None
    ]
    if not candidates:
        raise ValueError("validation split cannot select a semantic threshold")
    chosen = max(
        candidates,
        key=lambda point: (
            point["abstention_f1"],
            point["answerable_question_coverage"],
            -point["threshold"],
        ),
    )
    return float(chosen["threshold"])


def evaluate_pilot(
    root: Path = DEFAULT_ROOT,
    splits: tuple[str, ...] = ("development", "validation"),
    top_k: int = DEFAULT_TOP_K,
    semantic_encoder: SentenceTransformersEncoder | None = None,
) -> dict[str, Any]:
    if top_k < 1:
        raise ValueError("top_k must be positive")
    if not splits or any(split not in {"development", "validation"} for split in splits):
        raise ValueError("evaluation accepts development and validation only; test is reserved")
    validate_pilot(root, splits)
    manifest = json.loads((root / "SOURCE_MANIFEST.json").read_text(encoding="utf-8"))
    documents_by_split: dict[str, list[Path]] = {split: [] for split in splits}
    for item in manifest["documents"]:
        path = _manifest_path(root, item["path"])
        if (
            item["split"] in documents_by_split
            and path.parent not in documents_by_split[item["split"]]
        ):
            documents_by_split[item["split"]].append(path.parent)
    split_data: dict[str, tuple[list[dict[str, Any]], list[Any], dict[str, list[Any]]]] = {}
    for split in splits:
        records = _read_jsonl(root / split / "questions.jsonl")
        passages = load_passages(documents_by_split[split])
        passage_by_document: dict[str, list[Any]] = {}
        for passage in passages:
            passage_by_document.setdefault(passage.document_name, []).append(passage)
        document_key_to_passages = {
            item["document_id"]: passage_by_document[Path(item["path"].replace("\\", "/")).name]
            for item in manifest["documents"]
            if item["split"] == split
        }
        split_data[split] = (records, passages, document_key_to_passages)

    retrieved: dict[str, list[RetrievalResult]] = {}
    records_by_split: dict[str, list[dict[str, Any]]] = {}
    evidence_hits: dict[str, bool] = {}
    retrieval_seconds: dict[str, float] = {}
    for split, (records, passages, passages_by_document) in split_data.items():
        records_by_split[split] = records
        retriever = Retriever(passages)
        retrieval_started = time.perf_counter()
        for record in records:
            results = retriever.search(record["question"], top_k, ["bm25", "dense"])
            retrieved[record["id"]] = results
            relevant_ids = _record_relevant_passage_ids(record, passages_by_document)
            evidence_hits[record["id"]] = bool(
                relevant_ids & {result.passage.id for result in results}
            )
        retrieval_seconds[split] = time.perf_counter() - retrieval_started

    decisions: dict[str, dict[str, bool]] = {
        "phase4_lexical_verifier": {},
        "always_abstain": {},
        "retrieval_only": {},
        "extractive_candidate": {},
    }
    candidate_answers: dict[str, str | None] = {}
    decision_seconds: dict[str, dict[str, float]] = {}
    for split, records in records_by_split.items():
        decision_seconds[split] = {
            "phase4_lexical_verifier": 0.0,
            "always_abstain": 0.0,
            "retrieval_only": 0.0,
            "extractive_candidate": 0.0,
        }
        for record in records:
            question_id = record["id"]
            results = retrieved[question_id]
            started = time.perf_counter()
            assessment = OfflineAnswerabilityVerifier().assess(record["question"], results)
            decisions["phase4_lexical_verifier"][question_id] = (
                assessment.state.value != "supported"
            )
            decision_seconds[split]["phase4_lexical_verifier"] += time.perf_counter() - started
            started = time.perf_counter()
            decisions["always_abstain"][question_id] = True
            decision_seconds[split]["always_abstain"] += time.perf_counter() - started
            started = time.perf_counter()
            decisions["retrieval_only"][question_id] = not bool(results)
            decision_seconds[split]["retrieval_only"] += time.perf_counter() - started
            started = time.perf_counter()
            candidate = _extractive_candidate(record["question"], results)
            candidate_answers[question_id] = candidate
            decisions["extractive_candidate"][question_id] = candidate is None
            decision_seconds[split]["extractive_candidate"] += time.perf_counter() - started

    output: dict[str, Any] = {
        "dataset": "answerability_v2",
        "annotation_status": "agent-generated provisional; no independent reviews",
        "configuration": {
            "top_k": top_k,
            "retriever": "deterministic BM25 + token overlap fused with reciprocal rank fusion",
            "candidate_extractor": "sentence overlap with fixed question-shape checks; no learned model",
            "test_split_used": False,
        },
        "method_limitations": {
            "phase4_lexical_verifier": "Deterministic lexical requirements; not entailment or factual verification.",
            "always_abstain": "Trivial lower coverage reference.",
            "retrieval_only": "Returns whenever retrieval is nonempty; retrieval is not evidence entailment.",
            "extractive_candidate": "Candidate availability is not answer correctness or claim support.",
            "semantic_similarity": "If enabled, cosine similarity is not entailment or factual verification.",
            "correctness_metrics": "Unavailable until independent answer/citation correctness annotations exist.",
        },
        "splits": {},
    }
    for split, records in records_by_split.items():
        expected_evidence = sum(
            bool(_record_relevant_passage_ids(record, split_data[split][2])) for record in records
        )
        by_category: dict[str, Any] = {}
        for category in sorted({record["category"] for record in records}):
            category_records = [record for record in records if record["category"] == category]
            by_category[category] = {
                name: _metrics(
                    category_records,
                    {record["id"]: method_decisions[record["id"]] for record in category_records},
                )
                for name, method_decisions in decisions.items()
            }
        output["splits"][split] = {
            "question_count": len(records),
            "answerable_count": sum(not record["expected_abstention"] for record in records),
            "unanswerable_count": sum(record["expected_abstention"] for record in records),
            "retrieval_evidence_hit_rate": (
                sum(evidence_hits[record["id"]] for record in records) / expected_evidence
                if expected_evidence
                else None
            ),
            "by_category": by_category,
            "latency_seconds": {
                "retrieval_total": retrieval_seconds[split],
                "retrieval_per_question": retrieval_seconds[split] / len(records),
                "phase4_decision_total": decision_seconds[split]["phase4_lexical_verifier"],
                "always_abstain_total": decision_seconds[split]["always_abstain"],
                "retrieval_only_decision_total": decision_seconds[split]["retrieval_only"],
                "extractive_candidate_total": decision_seconds[split]["extractive_candidate"],
                "timing_note": "Single local run; descriptive wall-clock timing, not a latency distribution.",
            },
            "methods": {
                name: _metrics(
                    records, {record["id"]: method_decisions[record["id"]] for record in records}
                )
                for name, method_decisions in decisions.items()
            },
            "candidate_answers": {
                record["id"]: candidate_answers[record["id"]]
                for record in records
                if candidate_answers[record["id"]] is not None
            },
        }

    if semantic_encoder is not None:
        semantic_started = time.perf_counter()
        sentence_map = {
            record["id"]: _sentences(retrieved[record["id"]])
            for records in records_by_split.values()
            for record in records
        }
        all_sentences = list(
            dict.fromkeys(sentence for items in sentence_map.values() for _, sentence in items)
        )
        document_vectors = semantic_encoder.encode_documents(all_sentences).vectors
        vector_by_sentence = dict(zip(all_sentences, document_vectors, strict=True))
        semantic_scores: dict[str, float] = {}
        for records in records_by_split.values():
            for record in records:
                query_vector = semantic_encoder.encode_query(record["question"])
                scores = [
                    cosine_similarity(query_vector, vector_by_sentence[sentence])
                    for _, sentence in sentence_map[record["id"]]
                ]
                semantic_scores[record["id"]] = max(scores, default=-1.0)
        if "validation" not in records_by_split:
            raise ValueError("semantic calibration requires the validation split")
        validation_records = records_by_split["validation"]
        validation_scores = {
            record["id"]: semantic_scores[record["id"]] for record in validation_records
        }
        curve = _threshold_curve(validation_records, validation_scores)
        selected_threshold = _select_threshold(curve)
        semantic_elapsed = time.perf_counter() - semantic_started
        output["semantic_calibration"] = {
            "model_name": semantic_encoder.config.model_name,
            "revision": semantic_encoder.config.revision,
            "device": semantic_encoder.config.device,
            "offline_only": True,
            "threshold_selected_on": "validation",
            "objective": "maximize abstention F1; tie-break by answerable-question coverage, then lower threshold",
            "selected_threshold": selected_threshold,
            "latency_seconds": {
                "total_including_first_encode": semantic_elapsed,
                "per_question": semantic_elapsed
                / sum(len(records) for records in records_by_split.values()),
                "timing_note": "Single local CPU run; includes initial model load when not already initialized.",
            },
            "validation_precision_recall_coverage_curve": curve,
            "splits": {},
        }
        for split, records in records_by_split.items():
            decisions_for_split = {
                record["id"]: semantic_scores[record["id"]] < selected_threshold
                for record in records
            }
            output["semantic_calibration"]["splits"][split] = {
                **_metrics(records, decisions_for_split),
                "scores": {record["id"]: semantic_scores[record["id"]] for record in records},
            }
    output["coverage_risk"] = {
        "status": "not_available",
        "reason": "No independently reviewed answer-correctness labels are present.",
    }
    return output


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate and compare answerability v2 pilot methods"
    )
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--split", action="append", choices=("development", "validation", "test"))
    parser.add_argument("--top-k", type=int, default=DEFAULT_TOP_K)
    parser.add_argument(
        "--semantic", action="store_true", help="opt in to cached pinned MiniLM similarity"
    )
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--build-review-worksheets", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.validate_only:
        result: dict[str, Any] = validate_pilot(args.root)
    elif args.build_review_worksheets:
        blind, adjudication = write_review_worksheets(args.root)
        result = {"review_worksheets": [str(blind), str(adjudication)]}
    else:
        splits = tuple(args.split or ("development", "validation"))
        if "test" in splits:
            parser.error("test split is reserved and cannot be evaluated")
        encoder = None
        if args.semantic:
            os.environ["HF_HUB_OFFLINE"] = "1"
            os.environ["TRANSFORMERS_OFFLINE"] = "1"
            encoder = SentenceTransformersEncoder(EmbeddingConfig(device="cpu"))
        result = evaluate_pilot(args.root, splits, args.top_k, encoder)
    serialized = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        if args.output.exists():
            parser.error(f"refusing to overwrite existing result: {args.output}")
        args.output.write_text(serialized, encoding="utf-8")
    sys.stdout.write(serialized)


if __name__ == "__main__":
    main()
