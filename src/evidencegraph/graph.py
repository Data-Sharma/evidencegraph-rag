from __future__ import annotations

from .models import EvidenceGraph, GraphEdge, GraphNode, RetrievalResult


def build_graph(question: str, results: list[RetrievalResult], state: str) -> EvidenceGraph:
    nodes = [GraphNode("question", "question", question, {"state": state})]
    edges: list[GraphEdge] = []
    for result in results:
        passage = result.passage
        document_id = f"document:{passage.document_id}"
        passage_id = f"passage:{passage.id}"
        if not any(node.id == document_id for node in nodes):
            nodes.append(GraphNode(document_id, "document", passage.document_name, {"version": passage.version}))
            edges.append(GraphEdge(passage_id, document_id, "CONTAINS"))
        nodes.append(GraphNode(passage_id, "passage", passage.text, {"score": result.score}))
        edges.append(GraphEdge(passage_id, "question", "RETRIEVED_FOR", result.score))
    return EvidenceGraph(nodes, edges)
