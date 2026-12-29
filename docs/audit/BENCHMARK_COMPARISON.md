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

## Phase 2 pinned reruns

The three new outputs
`retrieval-phase2-development-pinned.json`,
`retrieval-phase2-heldout-pinned.json`, and
`retrieval-phase2-hard-negatives-pinned.json` were generated with the same
documents, questions, passage labels, and metric implementation as their
corresponding historical runs. The hard-negative corpus combines the
preserved held-out documents with its five additional documents. No benchmark
input or historical result was changed.

The approved local snapshot was used offline:
`sentence-transformers/all-MiniLM-L6-v2`,
revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, dimension 384, CPU.
Versions recorded were Sentence Transformers 6.2.0, Torch 2.15.0,
Transformers 5.27.1, and FastAPI 0.170.2. Runs recorded Git HEAD
`c3eff0b57a1f2ff8e17c8198f8c577bbe2f4be50` and `git_worktree_clean=false`.
The new caches were initially empty; preparation reported 40/0, 6/0, and
11/0 hits/misses. A repeated hard-negative run reported 11 hits and 0 misses.
Full semantic evaluation elapsed times were 90.76, 27.10, and 26.27 seconds,
respectively; these are single CPU wall-clock measurements including model
initialization and query encoding.

Each cell below is `Recall@1/@3/@5 | Precision@1/@3/@5 | MRR`.

| Corpus | BM25 | Token overlap | Hybrid | Semantic |
|---|---|---|---|---|
| Development | `.870/.935/.957 | .913/.333/.209 | .935` | `.848/.935/.957 | .870/.333/.209 | .913` | `.870/.935/.957 | .913/.333/.209 | .935` | `.870/1.000/1.000 | .913/.362/.217 | .957` |
| Held-out | `.882/.971/1.000 | .882/.333/.212 | .941` | `.882/1.000/1.000 | .882/.353/.212 | .941` | `.882/1.000/1.000 | .882/.353/.212 | .941` | `.794/.912/1.000 | .824/.314/.212 | .887` |
| Hard negatives | `.794/.971/1.000 | .824/.333/.212 | .912` | `.794/.971/1.000 | .824/.333/.212 | .912` | `.735/.971/1.000 | .765/.333/.212 | .882` | `.853/.971/1.000 | .882/.333/.212 | .931` |

Pinned results reproduce the descriptive ranking pattern: semantic retrieval
improves Recall@3 and MRR on development and hard negatives, while lexical
methods rank evidence better at the top on the earlier held-out set. Differences
remain small-sample observations and are not evidence of general superiority.
The historical outputs still have a null revision field; only these new runs
are attributed to the pinned revision.

## Phase 3 clean-worktree rerun

The final outputs are the `retrieval-phase3-final-{development,heldout,hard-negatives}.json`
files in local ignored `data/results/`. They used the same corpus/question
files and metrics, with model and cache settings unchanged. Each records commit
`ccdc3807db5e3b345e524cd0107432a28b62d7bc` and `git_worktree_clean=true`.
Semantic cache hit/miss counts were 40/0, 6/0, and 11/0; full-run CPU wall
times were 70.80, 20.88, and 19.73 seconds. Metric values matched the pinned
Phase 2 table above. Hugging Face and Transformers offline flags were enabled,
and the pinned local snapshot was used without downloading a model.

The matching application-path answerability outputs are
`answerability-phase3-final-{development,heldout,hard-negatives}.json`.
They also record the clean commit. All 7 labeled-unanswerable examples still
returned non-abstaining `unassessed` results. The separate answerability
assessment is not included in the retrieval-metric averages.
