from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EvidenceState(str, Enum):
    SUFFICIENT = "sufficient"
    PARTIAL = "partial"
    CONFLICTING = "conflicting"
    INSUFFICIENT = "insufficient"
    UNAVAILABLE = "unavailable"
    UNASSESSED = "unassessed"

    @property
    def abstains(self) -> bool:
        return self in {
            EvidenceState.CONFLICTING,
            EvidenceState.INSUFFICIENT,
            EvidenceState.UNAVAILABLE,
        }


@dataclass(frozen=True)
class Document:
    id: str
    name: str
    text: str
    version: str = "unknown"


@dataclass(frozen=True)
class Passage:
    id: str
    document_id: str
    document_name: str
    text: str
    position: int
    version: str


@dataclass
class QueryPlan:
    category: str
    methods: list[str]
    top_k: int
    rerank: bool
    decompose: bool
    max_rounds: int
    budget: int
    subquestions: list[str] = field(default_factory=list)


@dataclass
class RetrievalResult:
    passage: Passage
    score: float
    method: str
    rank: int


@dataclass
class GraphNode:
    id: str
    kind: str
    label: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class GraphEdge:
    source: str
    target: str
    relation: str
    confidence: float = 1.0


@dataclass
class EvidenceGraph:
    nodes: list[GraphNode]
    edges: list[GraphEdge]


@dataclass
class Answer:
    text: str
    state: EvidenceState
    citations: list[dict[str, Any]]
    claims: list[dict[str, Any]]
    graph: EvidenceGraph
    diagnostics: dict[str, Any]
