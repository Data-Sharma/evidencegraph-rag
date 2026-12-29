# Phase 3 research validation

## Scope and verdict

This phase verified the existing Phase 2 implementation, audited current
results, exercised the application and UI, reviewed security exceptions, and
prepared release documentation. It did **not** create an answer-correctness
dataset, tune an abstention heuristic, or claim independent human agreement.
Those tasks require reviewed source material and actual independent reviewers.

The project is **not alpha-release ready**. The highest-risk measured gap is
that every labeled-unanswerable question in the current service-path datasets
returned a non-abstaining `unassessed` response.

## Phase 2 answerability results, independently recomputed

Counts below were recomputed from each result's `per_question` records.
Abstention is the positive class. Citation relevance is only overlap with
passage-level relevance labels, not verified support for the generated claim.

| Dataset | Questions (A/U) | Evidence states | TP/FP/TN/FN | Abstention P/R/F1 | Accuracy | False / missed abstention | Coverage | Citation proxy P/R; ID validity |
|---|---:|---|---|---|---:|---|---:|---|
| Development | 26 (23/3) | unassessed 26 | 0/0/23/3 | N/A / 0 / 0 | 0.8846 | 0 / 1.000 | 1.000 | 0.230 / 0.920; 1.000 |
| Held-out | 19 (17/2) | unassessed 19 | 0/0/17/2 | N/A / 0 / 0 | 0.8947 | 0 / 1.000 | 1.000 | 0.243 / 1.000; 1.000 |
| Hard negatives | 19 (17/2) | unassessed 19 | 0/0/17/2 | N/A / 0 / 0 | 0.8947 | 0 / 1.000 | 1.000 | 0.237 / 1.000; 1.000 |

`N/A` precision means there were no predicted abstentions. In this degenerate
case, F1 is reported as zero by the implementation. Accuracy is not factual
answer correctness: it counts the 40 answerable examples as non-abstaining
true negatives and misses all 7 unanswerable examples. All emitted claims were
unverified. Citation relevance totals were 23/100 (development), 18/74
(held-out), and 18/76 (hard negatives); 25, 18, and 18 relevant passage
judgments were present, respectively. All cited IDs resolved within their
corpora.

The evaluator marks `conflicting`, `insufficient`, and `unavailable` as
abstentions; `partial`, `sufficient`, and `unassessed` are non-abstaining.
`assess_evidence()` currently emits `unavailable` for no retrieval and
`unassessed` for nonempty retrieval. It does not infer sufficiency,
contradiction, or answer completeness. Threshold tuning on these fixtures
would be unsafe; no threshold was changed.

## Retrieval results

Metrics are averages on answerable questions only, in the order
`Recall@1/@3/@5 | Precision@1/@3/@5 | MRR`. Values are from the pinned real
model reruns already stored locally; no new model training or tuning occurred.

| Corpus | BM25 | Token overlap | Hybrid | Semantic |
|---|---|---|---|---|
| Development (23 answerable) | `.870/.935/.957 \| .913/.333/.209 \| .935` | `.848/.935/.957 \| .870/.333/.209 \| .913` | `.870/.935/.957 \| .913/.333/.209 \| .935` | `.870/1/1 \| .913/.362/.217 \| .957` |
| Held-out (17 answerable) | `.882/.971/1 \| .882/.333/.212 \| .941` | `.882/1/1 \| .882/.353/.212 \| .941` | `.882/1/1 \| .882/.353/.212 \| .941` | `.794/.912/1 \| .824/.314/.212 \| .887` |
| Hard negatives (17 answerable) | `.794/.971/1 \| .824/.333/.212 \| .912` | `.794/.971/1 \| .824/.333/.212 \| .912` | `.735/.971/1 \| .765/.333/.212 \| .882` | `.853/.971/1 \| .882/.333/.212 \| .931` |

Semantic retrieval improves MRR on development and hard negatives, but trails
lexical methods at top ranks on held-out. These are small-sample descriptive
results, not statistical evidence or general superiority. The approved
`sentence-transformers/all-MiniLM-L6-v2` snapshot is pinned to
`1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, dimension 384, CPU. Recorded
passage cache hit/miss counts were 40/0, 6/0, and 11/0; a repeated hard-negative
run recorded 11/0. Full semantic wall times were 90.76, 27.10, and 26.27
seconds. These are single full-run timings, not per-query distributions.

## Dataset integrity and annotation status

The existing development, held-out, and hard-negative question/document files
were unchanged. Their 64 question records continue to resolve to their
passage IDs. Existing historical baseline results were not overwritten.
Generated Phase 2 results are ignored local artifacts under `data/results/`.

No separate `evaluation/answerability_v2` dataset was created. Available
documents are small synthetic project fixtures without a source/licensing
manifest, and no independent human reviewer is available in this task.
Publishing 150 provisional labels as independent annotations would be
misleading. Existing label audits/templates are not evidence of independent
agreement. A reviewer-led dataset with source provenance and separate
development/validation/test splits remains blocked.

## Validation evidence

- Baseline before the security and frontend test additions: 93 tests passed.
- Final test, line/branch coverage, lint, type, package, and wheel checks:
  recorded below after the final verification run.
- Streamlit coverage is `AppTest` with mocked HTTP responses, not browser-based
  end-to-end testing against a live API.
- The Git provenance helper invokes only fixed read-only Git arguments with no
  shell, a resolved executable, and a five-second timeout; failures produce
  explicit provenance error codes.
- Bandit reported no unsuppressed findings. It notes three rule-specific
  `nosec` suppressions, including static Git provenance subprocess use.
- pip-audit reported no known vulnerabilities in the installed environment;
  it skipped the editable project distribution because it is not published.
- `pip check` passed. History-wide Gitleaks and final package checks are
  recorded after they are run; they do not certify ignored files or external
  copies.
- Remote CI, Python 3.10, and Linux were not run locally.

## Phase comparison

| Metric | Phase 1 | Phase 2 | Phase 3 |
|---|---:|---:|---:|
| Passing tests | 71 (reported baseline) | 93 (reproduced before Phase 3) | final run pending |
| Line coverage | 82% (reported baseline) | 88% (recomputed) | final run pending |
| Branch coverage | 79% reported (definition not independently checked) | 75.4% actual branches | final run pending |
| Critical module coverage | N/A | below 90% in several modules | final run pending |
| Abstention precision | N/A | N/A (0 predicted positives) | not tuned |
| Abstention recall | N/A | 0/7 | not tuned |
| Abstention F1 | N/A | 0 | not tuned |
| Answer correctness | N/A | N/A | N/A |
| Unsupported-answer rate | N/A | N/A | N/A |
| Citation correctness | N/A | N/A; only relevance proxies | N/A |
| Secret scan findings | NOT RUN | 0 reported | pending post-commit scan |
| Dependency vulnerabilities | 0 reported | 0 reported | final scan pending |
| Package build | PASS | PASS (prior) | final run pending |
| Remote CI | NOT RUN | NOT RUN | NOT RUN |

The prior Phase 2 phrase “85% branch-inclusive” was not an actual branch
percentage. With coverage.py's branch data, the measured values are
88.0% statement coverage, 75.4% branch coverage, and 85.3% combined coverage.
These denominators are reported separately here.

## Release blockers and next action

The API remains unauthenticated and local-only; model and dataset provenance
must be reviewed; independent answer correctness and abstention labels do not
exist; critical module coverage is uneven; no license or citation author
metadata has been approved; and remote CI is unobserved.

**Recommended immediate action:** recruit independent annotators and establish
source/licensing provenance for a new answer-correctness and abstention
development/validation/test dataset before designing any abstention threshold.
