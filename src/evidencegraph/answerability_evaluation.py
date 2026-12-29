from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from collections import Counter, defaultdict
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from .evaluation import EvaluationQuestion, _git_provenance, load_passages, load_questions
from .models import Answer, EvidenceState
from .service import EvidenceGraphService
from .storage import Store


def _outcome(answer: Answer, question: EvaluationQuestion) -> dict[str, Any]:
    return {
        "question_id": question.id,
        "question_type": question.question_type,
        "answerable": question.answerable,
        "state": answer.state.value,
        "answerability_assessment": answer.answerability_assessment.value,
        "abstained": answer.abstained,
        "evidence_available": answer.evidence_available,
        "answer_generation": answer.answer_generation.value,
        "factual_verification": answer.factual_verification.value,
        "supporting_passage_ids": answer.diagnostics["answerability"]["supporting_passage_ids"],
        "missing_facts": answer.diagnostics["answerability"]["missing_facts"],
        "answerability_reason": answer.diagnostics["answerability"]["reason"],
        "relevant_passage_ids": sorted(question.relevant_passage_ids),
        "citation_ids": [citation["passage_id"] for citation in answer.citations],
        "verified_claim_count": sum(bool(claim.get("verified")) for claim in answer.claims),
        "claim_count": len(answer.claims),
    }


def _safe_ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def summarize_answerability(
    outcomes: list[dict[str, Any]],
    corpus_passage_ids: set[str],
) -> dict[str, Any]:
    counts = {
        "true_positive_abstention": 0,
        "false_positive_abstention": 0,
        "true_negative_abstention": 0,
        "false_negative_abstention": 0,
    }
    state_counts = Counter(outcome["state"] for outcome in outcomes)
    cited_relevant = 0
    total_citations = 0
    valid_citations = 0
    total_relevant = 0
    evidence_available_count = 0
    definitive_answer_count = 0
    for outcome in outcomes:
        answerable = outcome["answerable"]
        abstained = outcome["abstained"]
        if not answerable and abstained:
            counts["true_positive_abstention"] += 1
        elif answerable and abstained:
            counts["false_positive_abstention"] += 1
        elif answerable:
            counts["true_negative_abstention"] += 1
        else:
            counts["false_negative_abstention"] += 1
        citations = outcome["citation_ids"]
        evidence_available_count += int(outcome["evidence_available"])
        definitive_answer_count += int(
            outcome["answer_generation"] != "not_generated" and not abstained
        )
        relevant = set(outcome["relevant_passage_ids"])
        total_citations += len(citations)
        valid_citations += sum(citation_id in corpus_passage_ids for citation_id in citations)
        cited_relevant += sum(citation_id in relevant for citation_id in citations)
        total_relevant += len(relevant)

    tp = counts["true_positive_abstention"]
    fp = counts["false_positive_abstention"]
    tn = counts["true_negative_abstention"]
    fn = counts["false_negative_abstention"]
    answerable_count = tn + fp
    unanswerable_count = tp + fn
    question_count = len(outcomes)
    metric_values = {
        "abstention_precision": _safe_ratio(tp, tp + fp),
        "abstention_recall": _safe_ratio(tp, tp + fn),
        "abstention_f1": _safe_ratio(2 * tp, 2 * tp + fp + fn),
        "answerability_classification_accuracy": _safe_ratio(tp + tn, question_count),
        "false_abstention_rate": _safe_ratio(fp, answerable_count),
        "missed_abstention_rate": _safe_ratio(fn, unanswerable_count),
        "answer_coverage": _safe_ratio(tn + fn, question_count),
        "definitive_answer_coverage": _safe_ratio(definitive_answer_count, question_count),
        "evidence_retrieval_coverage": _safe_ratio(evidence_available_count, question_count),
        "citation_precision_against_relevance_labels": _safe_ratio(cited_relevant, total_citations),
        "citation_recall_against_relevance_labels": _safe_ratio(cited_relevant, total_relevant),
        "citation_validity": _safe_ratio(valid_citations, total_citations),
        "selective_risk": None,
        "unsupported_answer_rate": None,
        "false_verification_rate": None,
        "claim_level_evidence_support": None,
        "contradiction_detection_accuracy": None,
        "partial_answer_quality": None,
    }
    unavailable_reasons = {
        "selective_risk": "No independently reviewed answer-correctness labels are present.",
        "unsupported_answer_rate": "Answerability and passage relevance do not establish answer correctness or support.",
        "false_verification_rate": "There are no independently assessed claim-verification labels; verified flags are counted separately.",
        "claim_level_evidence_support": "The dataset has passage relevance labels, not claim-to-passage support annotations.",
        "contradiction_detection_accuracy": "No contradiction ground-truth annotations are present.",
        "partial_answer_quality": "No partial-answer completeness annotations are present.",
    }
    return {
        "question_count": question_count,
        "answerable_question_count": answerable_count,
        "unanswerable_question_count": unanswerable_count,
        "confusion_matrix_abstention_positive": counts,
        "metrics": metric_values,
        "metric_denominators": {
            "abstention_precision": tp + fp,
            "abstention_recall": tp + fn,
            "abstention_f1": 2 * tp + fp + fn,
            "answerability_classification_accuracy": question_count,
            "false_abstention_rate": answerable_count,
            "missed_abstention_rate": unanswerable_count,
            "answer_coverage": question_count,
            "definitive_answer_coverage": question_count,
            "evidence_retrieval_coverage": question_count,
            "citation_precision_against_relevance_labels": total_citations,
            "citation_recall_against_relevance_labels": total_relevant,
            "citation_validity": total_citations,
            "selective_risk": None,
            "unsupported_answer_rate": None,
            "false_verification_rate": None,
            "claim_level_evidence_support": None,
            "contradiction_detection_accuracy": None,
            "partial_answer_quality": None,
        },
        "metric_definitions": {
            "abstention_precision": "TP / (TP + FP), with abstention as the positive class.",
            "abstention_recall": "TP / (TP + FN), with abstention as the positive class.",
            "abstention_f1": "2 * TP / (2 * TP + FP + FN).",
            "answerability_classification_accuracy": "(TP + TN) / all questions.",
            "false_abstention_rate": "FP / answerable questions.",
            "missed_abstention_rate": "FN / unanswerable questions.",
            "answer_coverage": "Non-abstaining responses / all questions.",
            "definitive_answer_coverage": "Responses with an extracted definitive answer / all questions.",
            "evidence_retrieval_coverage": "Questions with at least one retrieved passage / all questions.",
            "citation_precision_against_relevance_labels": "Cited labeled-relevant passage IDs / all emitted citation IDs.",
            "citation_recall_against_relevance_labels": "Cited labeled-relevant passage IDs / all labeled-relevant passage IDs.",
            "citation_validity": "Citation IDs present in the evaluation corpus / all emitted citation IDs.",
            "null": "A metric is null when its denominator is zero or its required annotation is unavailable.",
        },
        "unavailable_metric_reasons": unavailable_reasons,
        "evidence_state_counts": {
            state.value: state_counts.get(state.value, 0) for state in EvidenceState
        },
        "partial_response_count": state_counts.get(EvidenceState.PARTIAL.value, 0),
        "unassessed_nonabstaining_count": state_counts.get(EvidenceState.UNASSESSED.value, 0),
        "answerability_state_counts": dict(
            Counter(outcome["answerability_assessment"] for outcome in outcomes)
        ),
        "ambiguous_question_count": sum(
            "ambiguous" in outcome["question_type"].casefold() for outcome in outcomes
        ),
        "citation_counts": {
            "emitted": total_citations,
            "valid_passage_ids": valid_citations,
            "labeled_relevant": cited_relevant,
            "labeled_relevant_total": total_relevant,
        },
        "claim_counts": {
            "emitted": sum(outcome["claim_count"] for outcome in outcomes),
            "marked_verified": sum(outcome["verified_claim_count"] for outcome in outcomes),
        },
    }


def _evaluate_questions(
    store: Store,
    questions: list[EvaluationQuestion],
    corpus_passage_ids: set[str],
    top_k: int,
    max_rounds: int,
) -> dict[str, Any]:
    service = EvidenceGraphService(store, top_k=top_k, max_rounds=max_rounds)
    outcomes = [_outcome(service.ask(question.question)[1], question) for question in questions]
    summaries = summarize_answerability(outcomes, corpus_passage_ids)
    by_question_type: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for outcome in outcomes:
        by_question_type[outcome["question_type"]].append(outcome)
    summaries["by_question_type"] = {
        question_type: summarize_answerability(group, corpus_passage_ids)
        for question_type, group in sorted(by_question_type.items())
    }
    summaries["per_question"] = outcomes
    return summaries


def _document_files(directories: Path | Sequence[Path]) -> list[tuple[Path, Path]]:
    roots = [directories] if isinstance(directories, Path) else list(directories)
    return [(root, path) for root in roots for path in sorted(root.glob("*.md"))]


def _document_manifest(files: list[tuple[Path, Path]]) -> tuple[str, list[dict[str, str]]]:
    manifest = [
        {
            "directory": root.name,
            "name": path.name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        for root, path in files
    ]
    serialized = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(serialized).hexdigest(), manifest


def evaluate_application_answerability(
    documents: Path | Sequence[Path],
    questions_path: Path,
    top_k: int = 6,
    max_rounds: int = 2,
) -> dict[str, Any]:
    if top_k < 1:
        raise ValueError("top_k must be positive")
    if max_rounds < 1:
        raise ValueError("max_rounds must be positive")
    passages = load_passages(documents)
    questions = load_questions(questions_path, {passage.id for passage in passages})
    document_files = _document_files(documents)
    if not document_files:
        raise ValueError("answerability evaluation corpus contains no Markdown documents")
    with TemporaryDirectory(prefix="evidencegraph-answerability-") as temporary_directory:
        store = Store(Path(temporary_directory))
        for _root, path in document_files:
            store.add_document(path.name, path.read_text(encoding="utf-8"), version="fixture")
        metrics = _evaluate_questions(
            store,
            questions,
            {passage.id for passage in passages},
            top_k,
            max_rounds,
        )
    documents_hash, document_manifest = _document_manifest(document_files)
    return {
        "dataset": {
            "documents": list(dict.fromkeys(str(root) for root, _path in document_files)),
            "questions": str(questions_path),
            "document_count": len(document_files),
            "passage_count": len(passages),
            "question_sha256": hashlib.sha256(questions_path.read_bytes()).hexdigest(),
            "documents_manifest_sha256": documents_hash,
            "document_manifest": document_manifest,
        },
        "configuration": {"top_k": top_k, "max_rounds": max_rounds},
        "method": "EvidenceGraphService.ask (lexical retrieval + offline answerability verifier)",
        "policy": {
            "answerability_states": ["supported", "insufficient", "contradictory", "unassessed"],
            "warning": "The deterministic lexical verifier is not an entailment model; factual verification remains not performed.",
        },
        **metrics,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate actual EvidenceGraph service abstention behavior"
    )
    parser.add_argument("--documents", type=Path, action="append", required=True)
    parser.add_argument("--questions", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--top-k", type=int, default=6)
    parser.add_argument("--max-rounds", type=int, default=2)
    args = parser.parse_args()
    git_info = _git_provenance()
    commit = git_info["git_commit"]
    commit_suffix = commit[:12] if isinstance(commit, str) else "unknown"
    output = args.output or Path(
        f"data/results/answerability-{args.questions.parent.name}-{commit_suffix}.json"
    )
    if output.exists():
        parser.error(f"refusing to overwrite existing result: {output}")
    result = evaluate_application_answerability(
        args.documents,
        args.questions,
        top_k=args.top_k,
        max_rounds=args.max_rounds,
    )
    result["execution"] = {
        **git_info,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
