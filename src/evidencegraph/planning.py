from __future__ import annotations

import re

from .models import QueryPlan


def make_plan(query: str, top_k: int = 6, max_rounds: int = 2) -> QueryPlan:
    normalized = query.strip()
    lowered = normalized.lower()
    comparison = bool(re.search(r"\b(compare|difference|versus| vs\.?|between)\b", lowered))
    temporal = bool(re.search(r"\b(before|after|when|version|dated|changed|history)\b", lowered))
    exact = bool(re.search(r"\b(id|identifier|code|exactly|term|definition)\b", lowered))
    category = (
        "comparison" if comparison else "temporal" if temporal else "exact" if exact else "factual"
    )
    decompose = comparison or temporal or len(normalized.split()) > 22
    subquestions = []
    if decompose:
        parts = re.split(r"\s+(?:and|versus|vs\.?|between)\s+", normalized, flags=re.IGNORECASE)
        subquestions = [part.strip(" ?") for part in parts if len(part.split()) > 2][:3]
    return QueryPlan(
        category=category,
        methods=["bm25", "dense"] if not exact else ["bm25"],
        top_k=max(1, min(top_k, 20)),
        rerank=False,
        decompose=decompose,
        max_rounds=max(1, min(max_rounds, 3)),
        budget=max(1, min(max_rounds * top_k, 60)),
        subquestions=subquestions,
    )
