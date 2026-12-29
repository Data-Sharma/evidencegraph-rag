# Implementation report

## Correctness changes

- [retrieval.py](../../src/evidencegraph/retrieval.py): zero-score candidates
  no longer enter hybrid reciprocal-rank fusion; ties are stable by passage
  ID. Query tokens, corpus average length, and ID lookups are reused.
- [models.py](../../src/evidencegraph/models.py),
  [generation.py](../../src/evidencegraph/generation.py), and
  [service.py](../../src/evidencegraph/service.py): lexical overlap is not
  treated as entailment. Retrieved evidence is `unassessed`; output does not
  claim verification. Second-pass candidate merging is sorted and bounded.
- [graph.py](../../src/evidencegraph/graph.py): repeated passage results are
  deduplicated and document-to-passage provenance edges are explicit.
- [api.py](../../src/evidencegraph/api.py): uploads have a bounded request
  body and bounded file read, filename basenames are sanitized, and empty or
  invalid UTF-8 input is rejected.
- [config.py](../../src/evidencegraph/config.py): unsupported provider/model
  settings and out-of-range operational settings fail clearly.
- [storage.py](../../src/evidencegraph/storage.py): SQLite foreign-key and
  busy-timeout settings are explicit; document deletion removes related graph
  snapshots and discoverable local embedding-cache rows.
- [cache.py](../../src/evidencegraph/embeddings/cache.py): `:memory:` is
  rejected because the cache opens short-lived SQLite connections and could
  not provide persistent in-memory behavior.
- [sentence_transformers.py](../../src/evidencegraph/embeddings/sentence_transformers.py):
  model state is assigned only after dimension validation and the current
  dimension API is preferred with a fallback for older supported releases.
- [evaluation.py](../../src/evidencegraph/evaluation.py): malformed or
  duplicate inputs and unknown labels are rejected; unsupported metric
  denominators return `null` rather than fabricated values. A semantic metric
  variable collision found by mypy was corrected.
- [semantic_error_analysis.py](../../src/evidencegraph/semantic_error_analysis.py):
  missing relevant results are explicitly represented as observed failures.

Focused regressions cover these behaviors in `tests/`. Existing development,
held-out, and historical result files were not modified.

## Developer/release support

- Added pinned-action CI for Python 3.10 and 3.13 on Linux and Windows,
  including tests, coverage, lint/format, mypy, wheel build, Bandit, and
  pip-audit.
- Added weekly Dependabot checks for Python packages and GitHub Actions.
- Added [CONTRIBUTING.md](../../CONTRIBUTING.md) and updated the README's
  commands and descriptions to distinguish token overlap from learned
  embeddings and to state the evaluation and verification limits.

## Boundaries

The local API remains single-user and unauthenticated. No production routing,
retrieval algorithm, question, relevance label, or historical result was
replaced. The CI jobs were added but have not run on GitHub because this
branch was not pushed.

## Phase 2 additions

- Added an application-path answerability evaluator for
  `EvidenceGraphService.ask()`. It reports an abstention-positive confusion
  matrix and explicitly leaves claim correctness, selective risk, and other
  unsupported metrics unavailable.
- Pinned the default Sentence Transformers revision and expanded embedding
  cache identity to distinguish device and encoder settings as well as model
  revision, normalization, passage ID, and passage text hash.
- Added reproducibility metadata to evaluation CLI outputs: corpus/question
  hashes, Git HEAD and worktree state, runtime, dependency versions, hardware
  architecture, semantic configuration, latency, and cache counts. The CLI
  refuses to overwrite an existing result.
- Added Streamlit document listing/deletion and explicit connection/timeout
  error display. API behavior and production retrieval routing are unchanged.
- Declared the README as package long-description metadata after strict Twine
  validation exposed its omission.

The Phase 2 evidence and unresolved limits are recorded in
[`PHASE2_TRACEABILITY.md`](PHASE2_TRACEABILITY.md). Historical benchmark
results and labels were preserved.
