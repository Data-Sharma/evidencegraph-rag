from __future__ import annotations

import uuid

from .generation import answer_question
from .graph import build_graph
from .models import Answer
from .planning import make_plan
from .retrieval import Retriever, assess_evidence
from .storage import Store


class EvidenceGraphService:
    def __init__(self, store: Store, top_k: int = 6, max_rounds: int = 2):
        self.store = store
        self.top_k = top_k
        self.max_rounds = max_rounds

    def ask(self, question: str) -> tuple[str, Answer]:
        if not question.strip():
            raise ValueError("question cannot be empty")
        plan = make_plan(question, self.top_k, self.max_rounds)
        retriever = Retriever(self.store.passages())
        results = retriever.search(question, plan.top_k, plan.methods)
        state, confidence = assess_evidence(question, results)
        rounds = 1
        if state in {"partial", "insufficient"} and plan.max_rounds > 1 and plan.subquestions:
            for subquestion in plan.subquestions:
                results.extend(retriever.search(subquestion, plan.top_k, plan.methods))
            unique = {result.passage.id: result for result in results}
            results = list(unique.values())[: plan.budget]
            state, confidence = assess_evidence(question, results)
            rounds = 2
        graph = build_graph(question, results, state)
        answer = answer_question(question, results, state, graph, confidence)
        question_id = str(uuid.uuid4())
        self.store.save_graph(question_id, {"nodes": [n.__dict__ for n in graph.nodes], "edges": [e.__dict__ for e in graph.edges]})
        answer.diagnostics.update({"rounds": rounds, "plan": plan.__dict__, "question_id": question_id})
        return question_id, answer
