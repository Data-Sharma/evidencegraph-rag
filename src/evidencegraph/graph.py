from __future__ import annotations

from .models import EvidenceGraph, GraphEdge, GraphNode, RetrievalResult


def build_graph(question: str, results: list[RetrievalResult], state: str) -> EvidenceGraph:
    nodes = [GraphNode("question", "question", question, {"state": state})]
    edges: list[GraphEdge] = []
    documents: dict[str, GraphNode] = {}
    passages: dict[str, RetrievalResult] = {}
    for result in results:
        existing = passages.get(result.passage.id)
        if existing is not None:
            if existing.passage != result.passage:
                raise ValueError(f"conflicting passage data for ID {result.passage.id}")
            if result.score > existing.score:
                passages[result.passage.id] = result
            continue
        passages[result.passage.id] = result
    for result in passages.values():
        passage = result.passage
        document_id = f"document:{passage.document_id}"
        graph_passage_id = f"passage:{passage.id}"
        if document_id not in documents:
            documents[document_id] = GraphNode(
                document_id,
                "document",
                passage.document_name,
                {"version": passage.version},
            )
        nodes.append(GraphNode(graph_passage_id, "passage", passage.text, {"score": result.score}))
        edges.append(GraphEdge(document_id, graph_passage_id, "HAS_PASSAGE"))
        edges.append(GraphEdge(graph_passage_id, "question", "RETRIEVED_FOR", result.score))
    nodes[1:1] = list(documents.values())
    return EvidenceGraph(nodes, edges)
