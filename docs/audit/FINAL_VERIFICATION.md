# Final verification

## Status

**Local Phase 3 validation passed on Windows/Python 3.13.7; alpha release
readiness remains blocked.** The final semantic and answerability runs were
performed from a clean committed worktree at
`ccdc3807db5e3b345e524cd0107432a28b62d7bc`.

The Phase 3 suite completed with 101 passing tests. Coverage.py reports
88.2% statement coverage, 75.4% branch coverage, and 85.5% combined coverage.
Ruff check/format and mypy passed. Seven Streamlit AppTest cases use mocked
HTTP responses; they are not browser-based end-to-end coverage. `build`,
strict Twine checks, fresh-wheel installation, CLI checks, and a live
installed-wheel API lifecycle smoke test passed. The full dependency audit
has one unresolved Pillow advisory in the optional UI extra.

Answerability results were independently recomputed from per-question records.
All seven labeled-unanswerable questions across development, held-out, and
hard-negative sets returned non-abstaining `unassessed` results. The accuracy
figures are abstention-classification accuracy, not factual answer accuracy.
Citation measures are relevance-label proxies; no claim-correctness or
entailment labels exist.

The pinned four-method retrieval results are recorded in
[`BENCHMARK_COMPARISON.md`](BENCHMARK_COMPARISON.md). Semantic retrieval
improved MRR on development and hard negatives, but trailed lexical methods at
top ranks on held-out. The small synthetic samples support descriptive
comparisons only.

## Changes and Git

The uncommitted Phase 2 work was preserved and organized into local commits:

- `9e44f25` — application answerability evaluation.
- `75357f8` — pinned semantic embedding provenance and Git metadata handling.
- `33352b2` — Streamlit document management and AppTest coverage.
- `ca1655d` — security disclosure guidance and repository templates.
- `016fc8e` — evaluation and release documentation.
- `72ccf3b` — proposed alpha release notes.
- `e54e652` — declare current FastAPI test transport for development.
- `ccdc380` — make Git provenance tests independent of worktree state.
- Earlier commits `784fc09` and `c3eff0b` remain in history.

No commit was pushed, merged, or published. A license was not selected.
Historical evaluation question/document files were unchanged, and earlier
benchmark result files were not overwritten.

## Remaining release blockers

- Independent answer correctness and abstention labels do not exist; no
  independent reviewer agreement is claimed.
- Source-document provenance and licensing are incomplete. Do not select MIT
  or Apache-2.0 without rights review and maintainer authorization.
- The application has no authentication or tenant isolation and remains
  local-only.
- `embedding_index.py` and `semantic_error_analysis.py` have low line
  coverage (60.9% and 37.6%). The CI matrix has not run remotely; Python 3.10
  and Linux are unobserved.
- Citation metadata author details and private vulnerability-reporting
  configuration need maintainer confirmation.
- Pillow 13.0.0 in the optional UI dependency set is flagged by pip-audit as
  CVE-2026-137940; no fixed version is listed. Do not claim a clean full-extra
  dependency audit.

See the [alpha release checklist](ALPHA_RELEASE_CHECKLIST.md) and
[`PHASE3_RESEARCH_VALIDATION.md`](PHASE3_RESEARCH_VALIDATION.md) for measured
results and commands. The recommended immediate action is independent
annotation with verified source provenance, not retrieval or threshold
tuning.
