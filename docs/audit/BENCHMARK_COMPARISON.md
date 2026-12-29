# Benchmark comparison

## Protocol and caveats

The existing evaluator ran BM25, token overlap (`dense`), hybrid, and semantic
against the same passage collection and questions for each run, using the
existing passage-level judgments and metric implementations. Results are
averages over answerable questions only; the two unanswerable questions in
each 19-question held-out set do not contribute to Recall, Precision, or MRR.
The output explicitly says `abstention.status = not_implemented`.

The approved model was `sentence-transformers/all-MiniLM-L6-v2`, configured
revision **unspecified** (`null`), dimension 384, CPU. Result files are
`data/results/audit-after-fixes-{development,heldout,hard-negatives}-{lexical,semantic}.json`
and the separate hard-negative diagnostic is
`data/results/audit-after-fixes-hard-negatives-diagnostics.json`. They are
ignored local artifacts; historical benchmark paths were not overwritten.
The final repeated real-model run against the same SQLite caches had 40/0,
6/0, and 11/0 passage cache hits/misses for development, held-out, and
hard-negative data, respectively. All three observed zero cache misses.

Times are single local Windows/CPU full-evaluation wall-clock measurements.
Semantic timing includes model initialization, cache preparation, and query
encoding; it is not per-query latency or a p95. Comparisons are descriptive,
not statistically significant.

## Development set (26 questions; 23 answerable)

Each cell is `Recall@1/@3/@5 | Precision@1/@3/@5 | MRR`.

| Method | Metrics |
|---|---|
| BM25 | `.870/.935/.957 | .913/.333/.209 | .935` |
| Token overlap | `.848/.935/.957 | .870/.333/.209 | .913` |
| Hybrid | `.870/.935/.957 | .913/.333/.209 | .935` |
| Semantic | `.870/1.000/1.000 | .913/.362/.217 | .957` |

Semantic improved MRR and Recall@3/@5 over the lexical methods on this small
development set. This is not held-out evidence of general superiority.

## Held-out set (19 questions; 17 answerable)

| Method | Metrics |
|---|---|
| BM25 | `.882/.971/1.000 | .882/.333/.212 | .941` |
| Token overlap | `.882/1.000/1.000 | .882/.353/.212 | .941` |
| Hybrid | `.882/1.000/1.000 | .882/.353/.212 | .941` |
| Semantic | `.794/.912/1.000 | .824/.314/.212 | .887` |

Semantic ranked relevant evidence less effectively at the top than each
lexical method; all reached Recall@5 of 1.000.

## Hard-negative set (19 questions; 17 answerable)

| Method | Metrics |
|---|---|
| BM25 | `.794/.971/1.000 | .824/.333/.212 | .912` |
| Token overlap | `.794/.971/1.000 | .824/.333/.212 | .912` |
| Hybrid | `.735/.971/1.000 | .765/.333/.212 | .882` |
| Semantic | `.853/.971/1.000 | .882/.333/.212 | .931` |

The generated diagnostic recorded two semantic wins, two semantic failures,
two cases where lexical methods outperformed semantic, and 15 cases classified
as `none`. Both classified failure cases were tagged `broad topical similarity`;
this is a diagnostic hypothesis, not a relevance-label correction. The
separate agent-produced label audit and blank human review template are not
independent human confirmation.

## Interpretation

Semantic full-evaluation runtimes were 23.92 seconds (development), 23.02
seconds (held-out), and 23.29 seconds (hard-negative) on this local CPU run.
Semantic retrieval performed best by MRR on development and this hard-negative
set, but worse than lexical retrieval on the prior held-out set. The small
synthetic datasets and incomplete independent label review do not support
statistical or general superiority claims. Model revision is not pinned, and
abstention behavior is not measured; both limit reproducibility and evaluation
completeness.
