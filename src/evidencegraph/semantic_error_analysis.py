from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .embeddings import (
    DEFAULT_MODEL_NAME,
    EmbeddingCache,
    EmbeddingConfig,
    SentenceTransformersEncoder,
)
from .evaluation import load_passages, load_questions
from .retrieval import Retriever
from .semantic_retrieval import SemanticRetriever

DEFAULT_DOCUMENTS = Path("evaluation/heldout/documents")
DEFAULT_QUESTIONS = Path("evaluation/heldout/questions.jsonl")
DEFAULT_CACHE = Path("data/embeddings-heldout.db")
DEFAULT_OUTPUT = Path("data/results/semantic-error-analysis.json")


def _ranked_results(
    retriever: Retriever, question: str, methods: list[str] | None
) -> list[dict[str, Any]]:
    results = retriever.search(question, len(retriever.passages), methods)
    results.sort(key=lambda result: (-result.score, result.passage.id))
    return [
        {
            "passage_id": result.passage.id,
            "score": result.score,
            "rank": rank,
        }
        for rank, result in enumerate(results[:5], 1)
    ]


def _first_relevant(ranking: list[dict[str, Any]], relevant: set[str]) -> int | None:
    for item in ranking:
        if item["passage_id"] in relevant:
            return item["rank"]
    return None


def _classify(
    semantic: list[dict[str, Any]],
    lexical: list[dict[str, Any]],
    relevant: set[str],
) -> dict[str, str]:
    semantic_first = _first_relevant(semantic, relevant)
    lexical_first = _first_relevant(lexical, relevant)
    if semantic_first is None:
        return {
            "category": "missing relevant passage",
            "basis": "No labeled relevant passage appears in the semantic top five.",
            "status": "observed",
        }
    if lexical_first is None:
        return {
            "category": "semantic retrieval win",
            "basis": "A relevant passage appears in semantic top five but not in BM25 top five.",
            "status": "observed",
        }
    if semantic_first <= lexical_first:
        return {
            "category": "none",
            "basis": "Semantic first-relevant rank is not worse than the BM25 rank in the top five.",
            "status": "observed",
        }
    if semantic_first > 1:
        return {
            "category": "broad topical similarity",
            "basis": "A non-relevant passage is ranked above a relevant passage by semantic similarity; the category is a diagnostic hypothesis, not a label change.",
            "status": "hypothesis",
        }
    return {
        "category": "other / uncertain",
        "basis": "The semantic ranking is worse than BM25, but this report does not establish a more specific cause from scores alone.",
        "status": "hypothesis",
    }


def analyze(
    documents: Path = DEFAULT_DOCUMENTS,
    questions_path: Path = DEFAULT_QUESTIONS,
    cache_path: Path = DEFAULT_CACHE,
    model_name: str = DEFAULT_MODEL_NAME,
    revision: str | None = None,
    device: str = "cpu",
    dimension: int = 384,
) -> dict[str, Any]:
    passages = load_passages(documents)
    questions = load_questions(questions_path, {passage.id for passage in passages})
    baseline = Retriever(passages)
    encoder = SentenceTransformersEncoder(
        EmbeddingConfig(
            model_name=model_name,
            revision=revision,
            device=device,
            expected_dimension=dimension,
        )
    )
    semantic = SemanticRetriever(passages, encoder, EmbeddingCache(cache_path))
    prepared = semantic.prepare()
    if prepared.metadata is None:
        raise RuntimeError("semantic analysis has no embedding metadata")

    diagnostics: list[dict[str, Any]] = []
    for question in questions:
        if not question.answerable:
            continue
        relevant = set(question.relevant_passage_ids)
        rankings = {
            "semantic": [
                {
                    "passage_id": result.passage.id,
                    "score": result.score,
                    "rank": result.rank,
                }
                for result in semantic.search_prepared(question.question, prepared, 5)
            ],
            "bm25": _ranked_results(baseline, question.question, ["bm25"]),
            "token_overlap": _ranked_results(baseline, question.question, ["dense"]),
            "hybrid": _ranked_results(baseline, question.question, None),
        }
        classification = _classify(
            rankings["semantic"],
            rankings["bm25"],
            relevant,
        )
        diagnostics.append(
            {
                "question_id": question.id,
                "question_type": question.question_type,
                "query": question.question,
                "relevant_passage_ids": sorted(relevant),
                "relevance_reasons": question.relevance_reasons,
                "rankings": rankings,
                "first_relevant_rank": {
                    method: _first_relevant(ranking, relevant)
                    for method, ranking in rankings.items()
                },
                "semantic_failure": any(
                    item["passage_id"] not in relevant
                    and (
                        _first_relevant(rankings["semantic"], relevant) is None
                        or item["rank"] < _first_relevant(rankings["semantic"], relevant)
                    )
                    for item in rankings["semantic"]
                )
                or _first_relevant(rankings["semantic"], relevant) is None,
                "classification": classification,
            }
        )

    def rank_value(item: dict[str, Any], method: str) -> int:
        return item["first_relevant_rank"][method] or len(passages) + 1

    semantic_wins = [
        item["question_id"]
        for item in diagnostics
        if rank_value(item, "semantic")
        < min(rank_value(item, method) for method in ("bm25", "token_overlap", "hybrid"))
    ]
    semantic_failures = [item["question_id"] for item in diagnostics if item["semantic_failure"]]
    lexical_wins = [
        item["question_id"]
        for item in diagnostics
        if rank_value(item, "semantic")
        > min(rank_value(item, method) for method in ("bm25", "token_overlap", "hybrid"))
    ]
    category_counts: dict[str, int] = {}
    for item in diagnostics:
        category = item["classification"]["category"]
        category_counts[category] = category_counts.get(category, 0) + 1
    grouped: dict[str, dict[str, Any]] = {}
    for item in diagnostics:
        group = grouped.setdefault(
            item["question_type"],
            {
                "question_count": 0,
                "semantic_failure_count": 0,
                "semantic_win_count": 0,
                "first_relevant_rank_sum": {method: 0 for method in item["first_relevant_rank"]},
            },
        )
        group["question_count"] += 1
        group["semantic_failure_count"] += int(item["semantic_failure"])
        group["semantic_win_count"] += int(
            rank_value(item, "semantic")
            < min(rank_value(item, method) for method in ("bm25", "token_overlap", "hybrid"))
        )
        for method, rank in item["first_relevant_rank"].items():
            group["first_relevant_rank_sum"][method] += rank or len(passages) + 1
    for group in grouped.values():
        count = group["question_count"]
        group["mean_first_relevant_rank"] = {
            method: total / count for method, total in group.pop("first_relevant_rank_sum").items()
        }
    return {
        "dataset": {
            "documents": [str(path) for path in documents]
            if not isinstance(documents, Path)
            else [str(documents)],
            "questions": str(questions_path),
            "passage_count": len(passages),
            "question_count": len(questions),
            "answerable_question_count": sum(question.answerable for question in questions),
        },
        "semantic": {
            "model_name": prepared.metadata.model_name,
            "revision": prepared.metadata.revision,
            "dimension": prepared.metadata.dimension,
            "device": prepared.metadata.device,
            "cache_hits": prepared.cache_hits,
            "cache_misses": prepared.cache_misses,
        },
        "summary": {
            "semantic_win_question_ids": semantic_wins,
            "semantic_failure_question_ids": semantic_failures,
            "lexical_outperformed_semantic_question_ids": lexical_wins,
            "semantic_deeper_rank_question_ids": [
                item["question_id"]
                for item in diagnostics
                if rank_value(item, "semantic") > 1
                and rank_value(item, "semantic") <= len(passages)
            ],
            "category_counts": category_counts,
            "by_question_type": grouped,
        },
        "diagnostics": diagnostics,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze held-out semantic retrieval errors")
    parser.add_argument("--documents", type=Path, action="append", default=None)
    parser.add_argument("--questions", type=Path, default=DEFAULT_QUESTIONS)
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    result = analyze(args.documents or DEFAULT_DOCUMENTS, args.questions, args.cache)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["semantic"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
