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


class AnswerabilityState(str, Enum):
    SUPPORTED = "supported"
    INSUFFICIENT = "insufficient"
    CONTRADICTORY = "contradictory"
    UNASSESSED = "unassessed"


class AnswerGenerationState(str, Enum):
    EXTRACTIVE = "extractive"
    NOT_GENERATED = "not_generated"


class FactualVerificationState(str, Enum):
    NOT_PERFORMED = "not_performed"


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
    evidence_available: bool = False
    retrieved_passage_ids: list[str] = field(default_factory=list)
    evidence_text: str = ""
    answerability_assessment: AnswerabilityState = AnswerabilityState.UNASSESSED
    abstained: bool = True
    definitive_answer: str | None = None
    answer_generation: AnswerGenerationState = AnswerGenerationState.NOT_GENERATED
    factual_verification: FactualVerificationState = FactualVerificationState.NOT_PERFORMED
    diagnostics: dict[str, Any] = field(default_factory=dict)
