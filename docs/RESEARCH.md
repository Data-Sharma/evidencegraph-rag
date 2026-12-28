# Research notes

## Questions

This project tests whether query-aware retrieval and evidence assessment can reduce unsupported answers, whether a bounded second pass helps multi-part questions, and whether an explicit graph improves provenance debugging. These are hypotheses, not claims of superiority.

Relevant foundations include BM25 (Robertson and Zaragoza, 2009), reciprocal-rank fusion (Cormack et al., 2009), retrieval-augmented generation (Lewis et al., 2020), and self-reflective retrieval work such as Self-RAG (Asai et al., 2024). Public references: [RAG](https://arxiv.org/abs/2005.11401), [RRF](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf), and [Self-RAG](https://arxiv.org/abs/2310.11511).

## Selected engineering opportunity

The deliberately small contribution is integration with observable stopping conditions: a planner chooses lexical versus hybrid retrieval, a sufficiency signal can trigger one targeted pass, and the graph keeps provenance. This makes failure analysis measurable without an unconstrained agent loop. Token overlap is only a retrieval signal, not entailment or truth.

## Limitations

The offline implementation has no learned embeddings, cross-encoder, calibrated probabilities, or human-labeled benchmark. Results must be reported honestly after running the evaluation dataset; no performance numbers are included here.

