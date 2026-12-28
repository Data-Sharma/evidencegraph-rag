from __future__ import annotations

import math
from collections import Counter

from .models import Passage, RetrievalResult
from .text import tokenize


class Retriever:
    def __init__(self, passages: list[Passage]):
        self.passages = passages
        self.tokens = [tokenize(p.text) for p in passages]
        self.document_frequency = Counter(token for tokens in self.tokens for token in set(tokens))

    def _bm25(self, query: str, index: int) -> float:
        query_tokens = tokenize(query)
        if not query_tokens:
            return 0.0
        tokens = self.tokens[index]
        counts = Counter(tokens)
        average_length = sum(map(len, self.tokens)) / max(1, len(self.tokens))
        score = 0.0
        for token in query_tokens:
            if not counts[token]:
                continue
            df = self.document_frequency[token]
            idf = math.log(1 + (len(self.tokens) - df + 0.5) / (df + 0.5))
            tf = counts[token]
            score += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * len(tokens) / max(1, average_length)))
        return score

    def _dense(self, query: str, index: int) -> float:
        query_tokens = set(tokenize(query))
        passage_tokens = set(self.tokens[index])
        if not query_tokens or not passage_tokens:
            return 0.0
        return len(query_tokens & passage_tokens) / math.sqrt(len(query_tokens) * len(passage_tokens))

    def search(self, query: str, top_k: int = 6, methods: list[str] | None = None) -> list[RetrievalResult]:
        methods = methods or ["bm25", "dense"]
        scores: dict[str, tuple[float, str]] = {}
        for method in methods:
            raw = [
                (self._bm25(query, i) if method == "bm25" else self._dense(query, i), i)
                for i in range(len(self.passages))
            ]
            for rank, (score, index) in enumerate(sorted(raw, reverse=True)[:top_k], 1):
                key = self.passages[index].id
                scores[key] = (scores.get(key, (0.0, ""))[0] + 1 / (60 + rank), method)
        ordered = sorted(scores.items(), key=lambda item: item[1][0], reverse=True)[:top_k]
        return [
            RetrievalResult(self._passage_by_id(passage_id), score, method, rank)
            for rank, (passage_id, (score, method)) in enumerate(ordered, 1)
        ]

    def _passage_by_id(self, passage_id: str) -> Passage:
        return next(passage for passage in self.passages if passage.id == passage_id)


def assess_evidence(query: str, results: list[RetrievalResult]) -> tuple[str, float]:
    query_terms = set(tokenize(query))
    if not results or not query_terms:
        return "unavailable", 0.0
    covered = set().union(*(set(tokenize(result.passage.text)) for result in results))
    coverage = len(query_terms & covered) / len(query_terms)
    if coverage >= 0.65:
        return "sufficient", coverage
    if coverage >= 0.25:
        return "partial", coverage
    return "insufficient", coverage
