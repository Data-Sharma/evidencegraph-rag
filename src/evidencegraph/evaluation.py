from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import shutil
import subprocess  # nosec B404
import sys
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .embeddings import (
    DEFAULT_MODEL_NAME,
    EmbeddingCache,
    EmbeddingConfig,
    EmbeddingEncoder,
    SentenceTransformersEncoder,
)
from .models import Passage
from .retrieval import Retriever
from .semantic_retrieval import SemanticRetriever
from .text import chunk_text

DEFAULT_DOCUMENTS = Path("evaluation/fixtures/documents")
DEFAULT_QUESTIONS = Path("evaluation/fixtures/questions.jsonl")
DEFAULT_K_VALUES = (1, 3, 5)
DEFAULT_SEMANTIC_OUTPUT = Path("data/results/retrieval-baseline-semantic.json")


@dataclass(frozen=True)
class EvaluationQuestion:
    id: str
    question: str
    answerable: bool
    relevant_passage_ids: frozenset[str]
    relevance_reasons: dict[str, str]
    question_type: str = "unspecified"


def _document_id(name: str, text: str) -> str:
    return hashlib.sha256((name + "\0" + text).encode("utf-8")).hexdigest()[:16]


def load_passages(directory: Path | Sequence[Path]) -> list[Passage]:
    passages: list[Passage] = []
    seen_passage_ids: set[str] = set()
    directories = [directory] if isinstance(directory, Path) else list(directory)
    for source_directory in directories:
        for path in sorted(source_directory.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            document_id = _document_id(path.name, text)
            for position, content in enumerate(chunk_text(text)):
                passage_id = f"{document_id}:{position}"
                if passage_id in seen_passage_ids:
                    raise ValueError(f"duplicate evaluation passage ID: {passage_id}")
                seen_passage_ids.add(passage_id)
                passages.append(
                    Passage(
                        id=passage_id,
                        document_id=document_id,
                        document_name=path.name,
                        text=content,
                        position=position,
                        version="fixture",
                    )
                )
    if not passages:
        raise ValueError(f"evaluation corpus contains no Markdown passages: {directories}")
    return passages


def load_questions(path: Path, passage_ids: set[str]) -> list[EvaluationQuestion]:
    questions: list[EvaluationQuestion] = []
    seen_ids: set[str] = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            if not isinstance(record, dict):
                raise TypeError("question record must be an object")
            if not isinstance(record.get("id"), str) or not record["id"].strip():
                raise ValueError("question ID must be a non-empty string")
            if not isinstance(record.get("relevant_passage_ids"), list) or any(
                not isinstance(passage_id, str) for passage_id in record["relevant_passage_ids"]
            ):
                raise ValueError("relevant_passage_ids must be a list of strings")
            if not isinstance(record.get("relevance_reasons"), dict):
                raise TypeError("relevance_reasons must be an object")
            question = EvaluationQuestion(
                id=record["id"],
                question=record["question"],
                answerable=record["answerable"],
                relevant_passage_ids=frozenset(record["relevant_passage_ids"]),
                relevance_reasons=record["relevance_reasons"],
                question_type=record.get("question_type", "unspecified"),
            )
        except (KeyError, TypeError, json.JSONDecodeError) as exc:
            raise ValueError(f"invalid evaluation record at line {line_number}") from exc
        if question.id in seen_ids:
            raise ValueError(f"duplicate evaluation question id: {question.id}")
        if not isinstance(question.question, str) or not question.question.strip():
            raise ValueError(f"empty question text for {question.id}")
        if not isinstance(question.answerable, bool):
            raise TypeError(f"answerable must be boolean for {question.id}")
        if not isinstance(question.question_type, str) or not question.question_type.strip():
            raise ValueError(f"question_type must be non-empty for {question.id}")
        if not question.relevant_passage_ids <= passage_ids:
            unknown = sorted(question.relevant_passage_ids - passage_ids)
            raise ValueError(f"unknown passage IDs for {question.id}: {unknown}")
        if set(question.relevance_reasons) != set(question.relevant_passage_ids):
            raise ValueError(f"relevance reasons must match passage IDs for {question.id}")
        if any(
            not isinstance(reason, str) or not reason.strip()
            for reason in question.relevance_reasons.values()
        ):
            raise ValueError(f"relevance reasons must be non-empty for {question.id}")
        if question.answerable != bool(question.relevant_passage_ids):
            raise ValueError(f"answerability and relevance labels disagree for {question.id}")
        seen_ids.add(question.id)
        questions.append(question)
    if not questions:
        raise ValueError(f"evaluation dataset contains no questions: {path}")
    return questions


def _distribution_version(name: str) -> str | None:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def _git_provenance() -> dict[str, str | bool | None]:
    git = shutil.which("git")
    if git is None:
        return {
            "git_commit": None,
            "git_worktree_clean": None,
            "git_provenance_error": "git_unavailable",
        }
    try:
        commit = subprocess.run(  # nosec B603
            [git, "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout.strip()
        status = subprocess.run(  # nosec B603
            [git, "status", "--porcelain"],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout
    except subprocess.TimeoutExpired:
        return {
            "git_commit": None,
            "git_worktree_clean": None,
            "git_provenance_error": "git_command_timeout",
        }
    except (OSError, subprocess.CalledProcessError):
        return {
            "git_commit": None,
            "git_worktree_clean": None,
            "git_provenance_error": "git_command_failed",
        }
    return {
        "git_commit": commit,
        "git_worktree_clean": not status.strip(),
        "git_provenance_error": None,
    }


def _run_metadata(
    document_paths: Sequence[Path],
    questions_path: Path,
    passages: Sequence[Passage],
    questions: Sequence[EvaluationQuestion],
    semantic_config: EmbeddingConfig | None,
    cache_path: Path | None,
) -> dict[str, Any]:
    manifest = [
        {
            "corpus": root.name,
            "name": path.name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        for root in document_paths
        for path in sorted(root.glob("*.md"))
    ]
    serialized_manifest = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    semantic = semantic_config is not None
    return {
        "dataset": {
            "document_count": len(manifest),
            "passage_count": len(passages),
            "question_count": len(questions),
            "document_manifest": manifest,
            "document_manifest_sha256": hashlib.sha256(serialized_manifest).hexdigest(),
            "questions_name": questions_path.name,
            "questions_sha256": hashlib.sha256(questions_path.read_bytes()).hexdigest(),
        },
        "configuration": {
            "semantic_opt_in": semantic,
            "top_k_values": list(DEFAULT_K_VALUES),
            "semantic_model": (
                {
                    "model_name": semantic_config.model_name,
                    "revision": semantic_config.revision,
                    "dimension": semantic_config.expected_dimension,
                    "device": semantic_config.device,
                    "batch_size": semantic_config.batch_size,
                    "cache_name": cache_path.name if cache_path is not None else None,
                }
                if semantic_config is not None
                else None
            ),
        },
        "execution": {
            **_git_provenance(),
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "hardware": {
                "architecture": platform.machine(),
                "device": semantic_config.device if semantic_config else "cpu",
            },
            "dependency_versions": {
                "fastapi": _distribution_version("fastapi"),
                "sentence-transformers": (
                    _distribution_version("sentence-transformers") if semantic else None
                ),
                "torch": _distribution_version("torch") if semantic else None,
                "transformers": _distribution_version("transformers") if semantic else None,
            },
        },
    }


def _retrieved_ids(retriever: Retriever, question: str, method: str, k: int) -> list[str]:
    methods = {"bm25": ["bm25"], "token_overlap": ["dense"], "hybrid": None}
    if method not in methods:
        raise ValueError(f"unknown retriever: {method}")
    results = retriever.search(question, k, methods[method])
    results.sort(key=lambda result: (-result.score, result.passage.id))
    return [result.passage.id for result in results]


def recall_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    if k < 1:
        raise ValueError("k must be positive")
    if not relevant:
        raise ValueError("Recall@k requires at least one relevant passage")
    return len(set(retrieved[:k]) & relevant) / len(relevant)


def precision_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    if k < 1:
        raise ValueError("k must be positive")
    return len(set(retrieved[:k]) & relevant) / k


def reciprocal_rank(retrieved: list[str], relevant: set[str]) -> float:
    for rank, passage_id in enumerate(retrieved, 1):
        if passage_id in relevant:
            return 1 / rank
    return 0.0


def evaluate(
    passages: list[Passage],
    questions: list[EvaluationQuestion],
    k_values: tuple[int, ...] = DEFAULT_K_VALUES,
    semantic_encoder: EmbeddingEncoder | None = None,
    semantic_cache_path: Path | None = None,
    include_timing: bool = False,
) -> dict[str, Any]:
    if not k_values or any(k < 1 for k in k_values):
        raise ValueError("k_values must contain positive integers")
    if len(set(k_values)) != len(k_values):
        raise ValueError("k_values must not contain duplicates")
    retriever = Retriever(passages)
    answerable = [question for question in questions if question.answerable]
    methods: dict[str, Callable[[Retriever, str, str, int], list[str]]] = {
        method: _retrieved_ids for method in ("bm25", "token_overlap", "hybrid")
    }
    results: dict[str, Any] = {
        "question_count": len(questions),
        "answerable_question_count": len(answerable),
        "k_values": list(k_values),
        "abstention": {"status": "not_implemented"},
        "methods": {},
    }
    evaluation_started = time.perf_counter()
    semantic_retriever: SemanticRetriever | None = None
    prepared_semantic = None
    semantic_started = time.perf_counter()
    if semantic_encoder is not None or semantic_cache_path is not None:
        if semantic_encoder is None or semantic_cache_path is None:
            raise ValueError(
                "semantic evaluation requires both semantic_encoder and semantic_cache_path"
            )
        semantic_retriever = SemanticRetriever(
            passages,
            semantic_encoder,
            EmbeddingCache(semantic_cache_path),
        )
        prepared_semantic = semantic_retriever.prepare()
        metadata = prepared_semantic.metadata
        if metadata is None:
            raise RuntimeError("semantic evaluation has no embedding metadata")
        results["semantic"] = {
            "model_name": metadata.model_name,
            "revision": metadata.revision,
            "dimension": metadata.dimension,
            "device": metadata.device,
            "cache_hits": prepared_semantic.cache_hits,
            "cache_misses": prepared_semantic.cache_misses,
        }
    for method, retrieve in methods.items():
        method_started = time.perf_counter()
        method_metrics: dict[str, Any] = {}
        retrieved_by_question = {
            question.id: retrieve(retriever, question.question, method, len(passages))
            for question in questions
        }
        for k in k_values:
            recalls = []
            precisions = []
            for question in answerable:
                retrieved = retrieved_by_question[question.id]
                relevant = set(question.relevant_passage_ids)
                recalls.append(recall_at_k(retrieved, relevant, k))
                precisions.append(precision_at_k(retrieved, relevant, k))
            method_metrics[f"recall_at_{k}"] = sum(recalls) / len(recalls) if recalls else None
            method_metrics[f"precision_at_{k}"] = (
                sum(precisions) / len(precisions) if precisions else None
            )
        reciprocal_ranks = []
        for question in answerable:
            retrieved = retrieved_by_question[question.id]
            reciprocal_ranks.append(reciprocal_rank(retrieved, set(question.relevant_passage_ids)))
        method_metrics["mrr"] = (
            sum(reciprocal_ranks) / len(reciprocal_ranks) if reciprocal_ranks else None
        )
        results["methods"][method] = method_metrics
        if include_timing:
            method_metrics["elapsed_seconds"] = time.perf_counter() - method_started
    if semantic_retriever is not None and prepared_semantic is not None:
        retrieved_by_question = {
            question.id: [
                result.passage.id
                for result in semantic_retriever.search_prepared(
                    question.question,
                    prepared_semantic,
                    len(passages),
                )
            ]
            for question in questions
        }
        semantic_metrics: dict[str, Any] = {}
        for k in k_values:
            recalls = []
            precisions = []
            for question in answerable:
                retrieved = retrieved_by_question[question.id]
                relevant = set(question.relevant_passage_ids)
                recalls.append(recall_at_k(retrieved, relevant, k))
                precisions.append(precision_at_k(retrieved, relevant, k))
            semantic_metrics[f"recall_at_{k}"] = sum(recalls) / len(recalls) if recalls else None
            semantic_metrics[f"precision_at_{k}"] = (
                sum(precisions) / len(precisions) if precisions else None
            )
        semantic_metrics["mrr"] = (
            sum(
                reciprocal_rank(
                    retrieved_by_question[question.id], set(question.relevant_passage_ids)
                )
                for question in answerable
            )
            / len(answerable)
            if answerable
            else None
        )
        results["methods"]["semantic"] = semantic_metrics
        if include_timing:
            elapsed = time.perf_counter() - semantic_started
            semantic_metrics["elapsed_seconds"] = elapsed
            results["semantic"]["elapsed_seconds"] = elapsed
    if include_timing:
        results["timing"] = {"evaluation_elapsed_seconds": time.perf_counter() - evaluation_started}
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate deterministic EvidenceGraph retrievers")
    parser.add_argument("--documents", type=Path, action="append", default=None)
    parser.add_argument("--questions", type=Path, default=DEFAULT_QUESTIONS)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--semantic",
        action="store_true",
        help="opt in to learned semantic evaluation using Sentence Transformers",
    )
    parser.add_argument("--cache", type=Path, help="SQLite embedding cache for semantic evaluation")
    parser.add_argument("--model", default=DEFAULT_MODEL_NAME)
    parser.add_argument("--revision")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--dimension", type=int, default=384)
    args = parser.parse_args()
    output = args.output or (DEFAULT_SEMANTIC_OUTPUT if args.semantic else None)
    if output is not None and output.exists():
        parser.error(f"refusing to overwrite existing result: {output}")

    document_paths = args.documents or [DEFAULT_DOCUMENTS]
    passages = load_passages(document_paths)
    questions = load_questions(args.questions, {passage.id for passage in passages})
    semantic_encoder = None
    semantic_cache_path = None
    semantic_config = None
    if args.semantic:
        semantic_cache_path = args.cache or Path("data/embeddings.db")
        try:
            semantic_config = EmbeddingConfig(
                model_name=args.model,
                revision=args.revision,
                device=args.device,
                batch_size=args.batch_size,
                expected_dimension=args.dimension,
            )
            semantic_encoder = SentenceTransformersEncoder(semantic_config)
        except ValueError as exc:
            parser.error(str(exc))
    elif args.cache:
        parser.error("--cache requires --semantic")
    try:
        results = evaluate(
            passages,
            questions,
            semantic_encoder=semantic_encoder,
            semantic_cache_path=semantic_cache_path,
            include_timing=True,
        )
    except (RuntimeError, ValueError) as exc:
        parser.error(str(exc))
    results.update(
        _run_metadata(
            document_paths,
            args.questions,
            passages,
            questions,
            semantic_config,
            semantic_cache_path,
        )
    )
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
