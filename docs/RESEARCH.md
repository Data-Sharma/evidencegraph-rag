# Research notes

## Questions

This project tests whether query-aware retrieval and evidence assessment can reduce unsupported answers, whether a bounded second pass helps multi-part questions, and whether an explicit graph improves provenance debugging. These are hypotheses, not claims of superiority.

Relevant foundations include BM25 (Robertson and Zaragoza, 2009), reciprocal-rank fusion (Cormack et al., 2009), retrieval-augmented generation (Lewis et al., 2020), and self-reflective retrieval work such as Self-RAG (Asai et al., 2024). Public references: [RAG](https://arxiv.org/abs/2005.11401), [RRF](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf), and [Self-RAG](https://arxiv.org/abs/2310.11511).

## Selected engineering opportunity

The deliberately small contribution is integration with observable stopping conditions: a planner chooses lexical versus hybrid retrieval, a sufficiency signal can trigger one targeted pass, and the graph keeps provenance. This makes failure analysis measurable without an unconstrained agent loop. Token overlap is only a retrieval signal, not entailment or truth.

## Limitations

The production API remains lexical and has no learned embeddings, cross-encoder, calibrated probabilities, or entailment verifier. An opt-in Sentence Transformers component supports offline embedding preparation and isolated semantic retrieval/evaluation; it does not change API startup or routing. The small synthetic passage labels are human-authored and reviewable, but they have not been independently adjudicated. Results must be reported honestly and do not establish superiority.

