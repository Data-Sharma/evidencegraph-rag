# Semantic Retrieval Error Analysis

## Scope and reproducibility

This report analyzes the real held-out run using the existing six-passage corpus,
19-question file, passage labels, and cached
`sentence-transformers/all-MiniLM-L6-v2` embeddings. The diagnostic runner
recomputed the top-five rankings and scores for BM25, token overlap, hybrid,
and semantic retrieval. It did not change retrieval algorithms, labels, or
production routing.

Machine-readable details for every answerable question are in
[`semantic-error-analysis.json`](../data/results/semantic-error-analysis.json).
Each record contains the query, gold passage IDs and rationales, top-five IDs
and scores for all four methods, first-relevant ranks, and a failure
classification.

## Summary of observed outcomes

- 17 answerable questions were analyzed; two unanswerable questions were
  intentionally excluded from ranking diagnostics.
- Semantic retrieval failed to place a relevant passage ahead of every
  non-relevant top-five result on **3** questions: `h03`, `h14`, and `h16`.
- Semantic retrieval improved first-relevant rank over all lexical methods on
  **2** questions: `h09` and `h19`.
- Semantic retrieval tied the best first-relevant rank on the remaining
  questions, except for the three failures.
- Lexical methods had a better first-relevant rank than semantic retrieval on
  `h03`, `h14`, and `h16`.
- Semantic retrieval found a relevant passage at a deeper rank on those same
  three questions: ranks 3, 2, and 4 respectively.

The held-out aggregate result is consistent with this pattern: semantic MRR was
`0.8873`, compared with `0.9412` for BM25, token overlap, and hybrid.

## Failure diagnostics

| Question | Semantic first relevant | Best lexical rank | Observed ranking fact | Category |
|---|---:|---:|---|---|
| `h03` | 3 | 1 | Data-model and operations passages ranked above the security audit passage. | Broad topical similarity (hypothesis) |
| `h14` | 2 | 1 | Deployment and security passages ranked above the operations passage about paused consumers. | Broad topical similarity (hypothesis) |
| `h16` | 4 | 1 | Data-model, security, and operations passages ranked above the deployment storage passage. | Broad topical similarity (hypothesis) |

The category is deliberately conservative. The measured evidence establishes
the rank inversion, not the model's internal cause. “Broad topical similarity”
is supported as a working hypothesis because the distractors concern adjacent
operational/security topics and receive higher semantic scores. The report does
not support claims of lexical mismatch, missing context, or label error for
these questions.

## Controls and semantic wins

Semantic retrieval was a control success at rank 1 for most questions and
strictly improved over the lexical methods on:

- `h09`: “What remains after a document's content is deleted?”
- `h19`: “Which safeguards cover both stored uploads and their access?”

These are ranking observations, not evidence that semantic retrieval is
generally superior. The lexical methods also returned the relevant passages
within the top five for all answerable held-out questions, while semantic
retrieval did the same at a deeper rank for the three failures.

## What this benchmark suggests

On this small held-out corpus, lexical signals are stronger for exact
operational facts and for distinguishing neighboring technical documents.
Semantic retrieval can improve paraphrase-like questions and cross-topic
queries, but it can also blur closely related operational, security, and data
model concepts. The result is consistent with the aggregate held-out metrics,
where semantic retrieval trails lexical methods at Recall@1, Recall@3, and MRR
but matches Recall@5.

These conclusions are preliminary. The dataset has six passages, manually
reviewed labels, and a narrow topic distribution. It cannot establish
statistical significance, general model quality, or production behavior.
Unanswerable questions were not used to infer abstention because the current
retrieval metric run does not measure application abstention. The separate
Phase 2 service-path evaluation measures response states; on the held-out set,
both unanswerable questions returned non-abstaining `unassessed` responses.

## Exactly one next stage

Expand the independently authored held-out set with more multi-document and
lexically ambiguous technical questions, then repeat this same error analysis
before changing the model or adding routing logic.
