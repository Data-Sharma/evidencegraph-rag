# Remaining issues

## Release/security

1. **Not safe for untrusted network deployment.** Authentication,
   authorization, tenant isolation, rate limiting, encryption at rest, malware
   scanning, and deployment hardening do not exist. Keep this local-only.
2. **No history-wide credential scan.** `.env` is ignored, but the audit did
   not certify Git history or ignored local files.
3. **License decision pending.** Do not add a license without maintainer
   authorization. The project is not ready for a public release on this basis.
4. **No remote CI result.** The pinned cross-platform workflow is configured
   but has not run because the branch was not pushed.

## Correctness and research

5. **No factual verification component.** Evidence stays `unassessed`; no
   claim should be presented as independently verified.
6. **Abstention is not evaluated.** The benchmark output labels this as
   `not_implemented`; unanswerable questions are excluded from Recall,
   Precision, and MRR.
7. **Evaluation is small and synthetic.** The hard-negative set has 19
   questions, with 17 answerable; current label audit is not independent
   human agreement. Do not tune against or overinterpret these results.
8. **Model revision is unspecified.** The recorded revision is `null`; pin a
   reviewed model revision before treating semantic results as reproducible.

## Operations and quality

9. **Deletion has bounded discovery.** Matching embedding rows are deleted
   only from `embeddings*.db` and `embeddings*.sqlite` files under the
   configured data directory. External caches, backups, SQLite journals, and
   snapshots require separate lifecycle handling.
10. **Performance evidence is limited.** No load, concurrency, memory, or
    latency-distribution tests were run. Recorded semantic elapsed times
    include model startup/preparation.
11. **Coverage has no enforced threshold.** The measured line coverage is
    approximately 82%; CLI and semantic-error-analysis paths have notable
    untested branches.
12. **Cross-platform matrix is unobserved.** Only Windows/Python 3.13.7 ran
    locally; Python 3.10 and Linux depend on the newly added CI workflow.

The next task selected for this audit is explicit abstention evaluation, as
described in [FINAL_VERIFICATION.md](FINAL_VERIFICATION.md). Network exposure
remains prohibited regardless of that work.
