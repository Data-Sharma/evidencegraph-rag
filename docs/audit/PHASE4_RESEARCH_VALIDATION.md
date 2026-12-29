# Phase 4 answerability validation

## Root cause and implementation

Before Phase 4, `assess_evidence()` returned `unavailable` only when retrieval
returned nothing (or the query had no tokens). Every nonempty retrieval became
`unassessed`, and `EvidenceState.UNASSESSED.abstains` is false. Generation then
returned excerpts for those cases. There was no question-specific answerability
assessment or factual verifier, which explains the observed seven missed
abstentions.

The service now keeps `EvidenceState` unchanged and adds a separate,
deterministic offline answerability check. It evaluates lexical requirements,
same-sentence support, requested numbers, selected named-entity slots, and
simple yes/no polarity conflicts. Responses keep retrieved passages, citations,
and graph data even when abstaining. Extracted claims remain explicitly
unverified (`factual_verification=not_performed`); this heuristic is not an
entailment model.

No retrieval algorithms, production routing, datasets, relevance labels, or
historical result files were changed. The new evaluation outputs were written
under a unique temporary directory, not over existing benchmark paths.

## Abstention and coverage

The original and new service-path runs use the same 64 questions: 57 labeled
answerable and seven labeled unanswerable.

| Outcome | Before | After |
|---|---:|---:|
| True-positive abstentions | 0 | 7 |
| False-positive abstentions | 0 | 51 |
| True-negative abstentions | 57 | 6 |
| False-negative abstentions | 7 | 0 |
| Abstention precision | undefined | 12.1% |
| Abstention recall | 0.0% | 100.0% |
| Abstention F1 | 0.0% | 21.5% |
| False-abstention rate on answerable questions | 0.0% | 89.5% |
| Missed-abstention rate on unanswerable questions | 100.0% | 0.0% |
| Overall definitive-answer coverage | 100.0% | 9.4% |
| Definitive-answer coverage among labeled-answerable questions | 100.0% | 10.5% |

All 64 questions had retrieved evidence (100% evidence-retrieval coverage).
That is distinct from definitive-answer coverage. The policy catches all seven
existing negatives but rejects 51 of 57 answerable cases. This is a poor
operating tradeoff, not a resolved answerability problem. No rejection
threshold was tuned, and the current data do not support claiming a useful
general-purpose policy.

| Existing set | Questions (A/U) | TP | FP | TN | FN | Precision | Recall | F1 | False-abstention rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Development fixtures | 26 (23/3) | 3 | 21 | 2 | 0 | 12.5% | 100% | 22.2% | 91.3% |
| Held-out | 19 (17/2) | 2 | 15 | 2 | 0 | 11.8% | 100% | 21.1% | 88.2% |
| Hard negatives | 19 (17/2) | 2 | 15 | 2 | 0 | 11.8% | 100% | 21.1% | 88.2% |

The held-out and hard-negative figures are one-time descriptive measurements,
not independent test evidence and not a basis for another tuning pass. The
development set also lacks a separate validation split. All reported
answerability labels are the repository's existing synthetic annotations;
there are no independent answer-correctness annotations.

## Validation

- Full suite with branch coverage: **106 passed**; total statement coverage
  **89.1%**, branch coverage **78.0%**, and combined coverage **86.7%**. The
  new verifier module reports 96.3% statement, 90.0% branch, and 94.4%
  combined coverage.
- Focused answerability, service, and API tests: **34 passed**.
- Focused Streamlit AppTest tests: **7 passed**.
- Ruff lint and format checks: passed.
- Mypy: passed.
- Bandit: passed with the repository's existing rule-specific `nosec` warning
  for its fixed, read-only provenance subprocess.
- `pip check`: passed.
- Source distribution and wheel build: passed.
- `pip-audit --local --skip-editable --progress-spinner off`: failed only on
  Pillow 13.0.0 / CVE-2026-137940; the editable project itself was skipped.

No Python dependencies were added. Core, development, and semantic profiles
had no findings in the separate profile audit; the optional UI profile
introduces Pillow 13.0.0 through Streamlit. The GitHub advisory still lists no
patched version. Pillow's upstream fix is merged, but PyPI
`Pillow/13.1.0/json` returned 404 when checked on 2026-12-30. Do not mask the
finding or treat reachability analysis as a fixed dependency.

The advisory concerns crafted mode-I image data used with Pillow `ImageMath`
integer divide/modulo by `-1`, which can cause a process crash. EvidenceGraph
accepts only text/Markdown and does not directly invoke Pillow or `ImageMath`.
Streamlit brings Pillow into the optional UI environment, so that environment
remains affected; this is a dependency exposure, not evidence that the
vulnerable code path is reached by the current application UI.

## Human review and rights

No independent reviewer was available. No reviewer agreement is claimed and no
existing label was changed. A review procedure is documented in
[`docs/ANSWERABILITY_REVIEW_PROTOCOL.md`](../ANSWERABILITY_REVIEW_PROTOCOL.md);
the review itself and a fresh untouched test set remain outstanding.

The source-rights inventory is in
[`docs/audit/SOURCE_RIGHTS_INVENTORY.md`](SOURCE_RIGHTS_INVENTORY.md). No
project license or content-level source/author manifest was found. Dataset
authorship and origins, complete transitive dependency license coverage, and
the exact model-card license still require maintainer verification.

## Conclusion

The root defect was the lack of answerability logic after retrieval, not a
retrieval-ranking defect. The new heuristic removes the seven observed misses
but produces an unacceptable false-abstention rate. It must not be presented
as factual verification or as a validated release policy. A separately
authored, provenance-recorded development/validation set and a fresh,
independently reviewed test set are required before changing this policy.
