from __future__ import annotations

import math
from collections import Counter

from .models import Passage, RetrievalResult
from .text import tokenize


class Retriever:
    def __init__(self, passages: list[Passage]):
        unique_passages: dict[str, Passage] = {}
        for passage in passages:
            existing = unique_passages.get(passage.id)
            if existing is not None and existing != passage:
                raise ValueError(f"conflicting passage data for ID {passage.id}")
            unique_passages.setdefault(passage.id, passage)
        self.passages = list(unique_passages.values())
        self._passage_by_id_map = {passage.id: passage for passage in self.passages}
        self.tokens = [tokenize(passage.text) for passage in self.passages]
        self._average_length = sum(map(len, self.tokens)) / max(1, len(self.tokens))
        self.document_frequency = Counter(token for tokens in self.tokens for token in set(tokens))

    def _bm25(self, query_tokens: list[str], index: int) -> float:
        if not query_tokens:
            return 0.0
        tokens = self.tokens[index]
        counts = Counter(tokens)
        score = 0.0
        for token in query_tokens:
            if not counts[token]:
                continue
            df = self.document_frequency[token]
            idf = math.log(1 + (len(self.tokens) - df + 0.5) / (df + 0.5))
            tf = counts[token]
            score += (
                idf
                * tf
                * 2.2
                / (tf + 1.2 * (0.25 + 0.75 * len(tokens) / max(1, self._average_length)))
            )
        return score

    def _dense(self, query_tokens: set[str], index: int) -> float:
        passage_tokens = set(self.tokens[index])
        if not query_tokens or not passage_tokens:
            return 0.0
        return len(query_tokens & passage_tokens) / math.sqrt(
            len(query_tokens) * len(passage_tokens)
        )

    def search(
        self, query: str, top_k: int = 6, methods: list[str] | None = None
    ) -> list[RetrievalResult]:
        if top_k <= 0:
            return []
        methods = methods or ["bm25", "dense"]
        supported_methods = {"bm25", "dense"}
        unknown = set(methods) - supported_methods
        if unknown:
            raise ValueError(f"unknown retrieval methods: {sorted(unknown)}")
        if not methods:
            return []
        scores: dict[str, float] = {}
        query_tokens = tokenize(query)
        unique_query_tokens = set(query_tokens)
        for method in methods:
            raw = [
                (
                    self._bm25(query_tokens, i)
                    if method == "bm25"
                    else self._dense(unique_query_tokens, i),
                    i,
                )
                for i in range(len(self.passages))
            ]
            eligible = [(score, index) for score, index in raw if score > 0]
            eligible.sort(key=lambda item: (-item[0], self.passages[item[1]].id))
            for rank, (score, index) in enumerate(eligible[:top_k], 1):
                key = self.passages[index].id
                scores[key] = scores.get(key, 0.0) + 1 / (60 + rank)
        ordered = sorted(scores.items(), key=lambda item: (-item[1], item[0]))[:top_k]
        result_method = methods[0] if len(methods) == 1 else "hybrid"
        return [
            RetrievalResult(self._passage_by_id(passage_id), score, result_method, rank)
            for rank, (passage_id, score) in enumerate(ordered, 1)
        ]

    def _passage_by_id(self, passage_id: str) -> Passage:
        return self._passage_by_id_map[passage_id]


def assess_evidence(query: str, results: list[RetrievalResult]) -> tuple[str, float]:
    query_terms = set(tokenize(query))
    if not results or not query_terms:
        return "unavailable", 0.0
    covered = set().union(*(set(tokenize(result.passage.text)) for result in results))
    coverage = len(query_terms & covered) / len(query_terms)
    return "unassessed", coverage
