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
The final clean-worktree outputs are
`retrieval-phase3-final-development.json`,
`retrieval-phase3-final-heldout.json`, and
`retrieval-phase3-final-hard-negatives.json` (ignored local files under
`data/results/`). The corresponding answerability outputs use
`answerability-phase3-final-{development,heldout,hard-negatives}.json`.
All six runs record commit `ccdc3807db5e3b345e524cd0107432a28b62d7bc` and
`git_worktree_clean=true`. Dataset question/document hashes, Python/platform,
package versions, architecture, and model settings are recorded in the JSON.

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
passage cache hit/miss counts were 40/0, 6/0, and 11/0. Full semantic wall
times for the final clean runs were 70.80, 20.88, and 19.73 seconds. These are
single full-run timings, not per-query distributions.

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
- Final full suite: 101 passed on Windows/Python 3.13.7. Coverage is 88.2%
  statement, 75.4% branch, and 85.5% combined. Critical line coverage:
  answerability 98.2%, API 91.1%, evaluation 89.8%, retrieval 92.8%, service
  100%, semantic retrieval 91.2%, embedding index 60.9%, semantic error
  analysis 37.6%.
- Ruff check and format check, `mypy src`, Bandit, and `pip check` passed.
- `python -m build` exit 0; `python -m twine check --strict` exit 0 for both
  sdist and wheel. A fresh external venv installed the final wheel; app CLI,
  evaluation CLI, and answerability CLI help returned exit 0. A live Uvicorn
  smoke test verified health, ingestion, answer/citation, graph inspection,
  no-overlap abstention, deletion, and graph cleanup.
- A fresh `.[dev]` install exposed that current FastAPI TestClient requires
  `httpx2`; it is now declared alongside `httpx` for compatibility with the
  supported older FastAPI range. Six API tests passed in that fresh
  development environment.
- Streamlit coverage is `AppTest` with mocked HTTP responses, not browser-based
  end-to-end testing against a live API.
- The Git provenance helper invokes only fixed read-only Git arguments with no
  shell, a resolved executable, and a five-second timeout; failures produce
  explicit provenance error codes.
- Bandit reported no unsuppressed findings. It notes three rule-specific
  `nosec` suppressions, including static Git provenance subprocess use.
- `pip-audit --local --skip-editable` reported one advisory in the optional UI
  environment: Pillow 13.0.0, CVE-2026-137940 (GHSA-rr9w-vmjp-9cg9). The
  advisory has no fixed version listed. The API accepts only text and does not
  call Pillow ImageMath, but this remains a known optional-dependency finding;
  do not claim a clean full-environment audit. The editable project
  distribution was skipped.
- Gitleaks 8.30.1 scanned all available refs with `--log-opts=--all` and
  `--redact=100`: no leaks found, exit 0. The official archive SHA-256
  matched `d29144deff3a68aa93ced33dddf84b7fdc26070add4aa0f4513094c8332afc4e`.
- The history scan does not certify ignored local files, external copies,
  backups, or snapshots.
- Remote CI, Python 3.10, and Linux were not run locally.

## Phase comparison

| Metric | Phase 1 | Phase 2 | Phase 3 |
|---|---:|---:|---:|
| Passing tests | 71 (reported baseline) | 93 (reproduced before Phase 3) | 101 |
| Line coverage | 82% (reported baseline) | 88.0% (recomputed) | 88.2% |
| Branch coverage | 79% reported (definition not independently checked) | 75.4% actual branches | 75.4% |
| Critical module coverage | N/A | below 90% in several modules | 60.9% embedding index; 37.6% semantic error analysis |
| Abstention precision | N/A | N/A (0 predicted positives) | N/A (0 predicted positives) |
| Abstention recall | N/A | 0/7 | 0/7 |
| Abstention F1 | N/A | 0 | 0 |
| Answer correctness | N/A | N/A | N/A |
| Unsupported-answer rate | N/A | N/A | N/A |
| Citation correctness | N/A | N/A; only relevance proxies | N/A |
| Secret scan findings | NOT RUN | 0 reported | 0 across available Git refs |
| Dependency vulnerabilities | 0 reported | 0 reported | 1 optional UI advisory; no fix listed |
| Package build | PASS | PASS (prior) | PASS; strict Twine PASS |
| Remote CI | NOT RUN | NOT RUN | NOT RUN |

The prior Phase 2 phrase “85% branch-inclusive” was not an actual branch
percentage. With coverage.py's branch data, the measured values are
88.0% statement coverage, 75.4% branch coverage, and 85.3% combined coverage.
These denominators are reported separately here. The prior 85% figure is the
combined line-plus-branch report, not branch coverage.

## Reproduction commands

The final semantic reruns used the checked-in defaults (including the pinned
revision) and the existing SQLite caches. Model downloads were disabled:

```powershell
$env:HF_HUB_OFFLINE = "1"
$env:TRANSFORMERS_OFFLINE = "1"
python -m evidencegraph.evaluation --semantic `
  --documents evaluation\fixtures\documents `
  --questions evaluation\fixtures\questions.jsonl `
  --cache data\embeddings-phase2-development.db `
  --output data\results\retrieval-phase3-final-development.json
python -m evidencegraph.evaluation --semantic `
  --documents evaluation\heldout\documents `
  --questions evaluation\heldout\questions.jsonl `
  --cache data\embeddings-phase2-heldout.db `
  --output data\results\retrieval-phase3-final-heldout.json
python -m evidencegraph.evaluation --semantic `
  --documents evaluation\heldout\documents `
  --documents evaluation\heldout_hard_negatives\documents `
  --questions evaluation\heldout_hard_negatives\questions.jsonl `
  --cache data\embeddings-phase2-hard-negatives.db `
  --output data\results\retrieval-phase3-final-hard-negatives.json
```

The matching application-path answerability reruns were:

```powershell
python -m evidencegraph.answerability_evaluation `
  --documents evaluation\fixtures\documents `
  --questions evaluation\fixtures\questions.jsonl `
  --output data\results\answerability-phase3-final-development.json
python -m evidencegraph.answerability_evaluation `
  --documents evaluation\heldout\documents `
  --questions evaluation\heldout\questions.jsonl `
  --output data\results\answerability-phase3-final-heldout.json
python -m evidencegraph.answerability_evaluation `
  --documents evaluation\heldout\documents `
  --documents evaluation\heldout_hard_negatives\documents `
  --questions evaluation\heldout_hard_negatives\questions.jsonl `
  --output data\results\answerability-phase3-final-hard-negatives.json
```

All output paths are new; existing baselines were left intact.

The final local checks were run with:

```powershell
python -m pytest --cov=src/evidencegraph --cov-branch --cov-report=term-missing
ruff check .
ruff format --check .
mypy src
python -m bandit -r src
python -m pip_audit --local --skip-editable
python -m pip check
python -m build
python -m twine check --strict dist/*
```

## Release blockers and next action

The API remains unauthenticated and local-only; model and dataset provenance
must be reviewed; independent answer correctness and abstention labels do not
exist; critical module coverage is uneven; no license or citation author
metadata has been approved; and remote CI is unobserved.

**Recommended immediate action:** recruit independent annotators and establish
source/licensing provenance for a new answer-correctness and abstention
development/validation/test dataset before designing any abstention threshold.
