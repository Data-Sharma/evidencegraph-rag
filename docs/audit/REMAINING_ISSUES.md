# Remaining issues

## Release and security

1. **Not safe for untrusted network deployment.** Authentication,
   authorization, tenant isolation, rate limiting, encryption at rest, malware
   scanning, and deployment hardening do not exist. Keep this local-only.
2. **License decision pending.** Do not add a license without maintainer
   authorization. The project is not ready for a public release on this basis.
3. **No remote CI result.** The pinned cross-platform workflow is configured
   but has not run because the branch was not pushed.
4. **History scan has bounded scope.** Gitleaks 8.30.1 scanned all available
   Git refs with redaction and found no findings. Ignored local files and
   external copies were not certified.

## Correctness and research

5. **No factual verification component.** A deterministic offline heuristic
   now separates answerability and abstention from evidence state. It is not
   an entailment verifier; emitted claims remain `not_performed` for factual
   verification and are never marked verified.
6. **Answerability validation is provisional.** The new heuristic needs a
   separately authored development/validation protocol and a fresh,
   independently reviewed test set. Existing small synthetic datasets are
   descriptive only and must not be used to tune or claim generalization.
7. **Evaluation remains small and synthetic.** The hard-negative set has 19
   questions. The label audit and diagnostic classifications do not represent
   independent human agreement; do not tune against or overinterpret these
   results.
8. **Historical semantic results remain revision-unspecified.** New default
   runs pin revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, and their
   cache identity includes revision, device, normalization, encoder settings,
   and passage text. Historical files with a null revision remain null and
   should not be attributed to the new pin.

## Operations and quality

9. **Deletion has bounded discovery.** Matching embedding rows are deleted
   only from `embeddings*.db` and `embeddings*.sqlite` files under the
   configured data directory. External caches, backups, SQLite journals, and
   snapshots require separate lifecycle handling.
10. **Performance evidence is limited.** The benchmark records one full-run
    latency, not per-query distributions. No load, concurrency, memory, or
    latency-distribution tests were run.
11. **Coverage is not enforced.** The current full suite reports 88.2%
    statement coverage, 75.4% branch coverage, and 85.5% combined coverage.
    `embedding_index.py` and `semantic_error_analysis.py` remain below the
    earlier 90% critical-module target. The project has no minimum threshold.
12. **Cross-platform matrix is unobserved.** Only Windows/Python 3.13.7 ran
    locally; Python 3.10 and Linux depend on the configured CI workflow.
13. **Optional UI dependency advisory.** The installed Streamlit UI extra
    brings Pillow 13.0.0, reported by pip-audit as CVE-2026-137940 /
    GHSA-rr9w-vmjp-9cg9. No fixed version is listed. The current app only
    accepts text and does not call Pillow ImageMath, but this remains a
    release dependency finding until upstream publishes a fix and the extra
    is re-audited.
14. **Rights inventory is incomplete.** The repository has no license or
    content-level source/author manifest. Project ownership, corpus provenance,
    dependency license coverage, and the model-card license still require
    maintainer verification; see `docs/audit/SOURCE_RIGHTS_INVENTORY.md`.
