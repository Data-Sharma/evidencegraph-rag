from __future__ import annotations

import uuid

from .answerability import OfflineAnswerabilityVerifier
from .generation import answer_question
from .graph import build_graph
from .models import Answer, RetrievalResult
from .planning import make_plan
from .retrieval import Retriever, assess_evidence
from .storage import Store


class EvidenceGraphService:
    def __init__(
        self,
        store: Store,
        top_k: int = 6,
        max_rounds: int = 2,
        answerability_verifier: OfflineAnswerabilityVerifier | None = None,
    ):
        self.store = store
        self.top_k = top_k
        self.max_rounds = max_rounds
        self.answerability_verifier = answerability_verifier or OfflineAnswerabilityVerifier()

    def ask(self, question: str) -> tuple[str, Answer]:
        if not question.strip():
            raise ValueError("question cannot be empty")
        plan = make_plan(question, self.top_k, self.max_rounds)
        retriever = Retriever(self.store.passages())
        results = retriever.search(question, plan.top_k, plan.methods)
        state, evidence_coverage = assess_evidence(question, results)
        rounds = 1
        if evidence_coverage < 0.25 and plan.max_rounds > 1 and plan.subquestions:
            merged = {result.passage.id: result for result in results}
            for subquestion in plan.subquestions[: plan.max_rounds - 1]:
                additions = retriever.search(subquestion, plan.top_k, plan.methods)
                previous_ids = set(merged)
                for result in additions:
                    existing = merged.get(result.passage.id)
                    if existing is None:
                        merged[result.passage.id] = result
                    else:
                        merged[result.passage.id] = RetrievalResult(
                            result.passage,
                            existing.score + result.score,
                            "hybrid" if len(plan.methods) > 1 else result.method,
                            min(existing.rank, result.rank),
                        )
                if set(merged) == previous_ids:
                    break
                results = sorted(
                    merged.values(),
                    key=lambda result: (-result.score, result.passage.id),
                )[: plan.budget]
                merged = {result.passage.id: result for result in results}
                rounds += 1
            state, evidence_coverage = assess_evidence(question, results)
        answerability = self.answerability_verifier.assess(question, results)
        graph = build_graph(question, results, state)
        answer = answer_question(
            question,
            results,
            state,
            graph,
            evidence_coverage,
            answerability,
        )
        question_id = str(uuid.uuid4())
        self.store.save_graph(
            question_id,
            {
                "nodes": [n.__dict__ for n in graph.nodes],
                "edges": [e.__dict__ for e in graph.edges],
            },
        )
        answer.diagnostics.update(
            {
                "rounds": rounds,
                "plan": plan.__dict__,
                "question_id": question_id,
                "evidence_assessment": "lexical_overlap_only",
            }
        )
        return question_id, answer
