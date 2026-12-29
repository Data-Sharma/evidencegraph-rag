# Remaining issues

## Release and security

1. **Not safe for untrusted network deployment.** Authentication,
   authorization, tenant isolation, rate limiting, encryption at rest, malware
   scanning, and deployment hardening do not exist. Keep this local-only.
2. **License decision pending.** Do not add a license without maintainer
   authorization. The project is not ready for a public release on this basis.
3. **Security CI remains blocked by Pillow.** On commit `d4a2d569`, both
   remote runs passed all Ubuntu/Windows core and Python 3.10/3.13 UI jobs.
   Both security jobs fail only on Pillow 13.0.0 / CVE-2026-137940. The earlier
   Linux source-hash failure was fixed by normalizing line endings before
   hashing; source integrity now validates across CRLF/LF checkouts.
4. **History scan has bounded scope.** Gitleaks 8.30.1 scanned all available
   Git refs with redaction and found no findings. Ignored local files and
   external copies were not certified.

## Correctness and research

5. **No factual verification component.** A deterministic offline heuristic
   now separates answerability and abstention from evidence state. It is not
   an entailment verifier; emitted claims remain `not_performed` for factual
   verification and are never marked verified.
6. **Answerability validation is not independent.** A 30-record synthetic
   development/validation/test pilot now has three blank blind reviewer CSVs,
   separate reviewer copies, version/source-hash checks, deterministic
   validation, and an adjudication workflow. All labels remain provisional;
   no human decision or agreement is recorded. The test split is unscored but
   visible in the repository, so it is not sealed or independently controlled.
7. **Historical evaluation remains small.** The hard-negative set has 19
   questions and overlaps held-out source documents. Use those runs only as
   historical regression measurements, not as untouched final-test evidence.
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
10. **Performance evidence is limited.** One local cold-process MiniLM run
    took 28.80 seconds for 20 pilot questions on CPU, including initialization
    (about 1.44 seconds/question). Parameter tensors total 86.64 MiB, but peak
    process RSS, latency distributions, concurrency, and broader hardware
    behavior were not measured.
11. **Coverage is not enforced.** The current 129-test suite reports 87.76%
    statement, 76.86% branch, and 85.05% combined coverage. The project has no
    configured minimum; `embedding_index.py` and `semantic_error_analysis.py`
    remain below earlier critical-module goals.
12. **Cross-platform Phase 5 matrix passed.** Local validation used Windows/
    Python 3.13.7; the follow-up remote run passed core tests on Ubuntu and
    Windows with Python 3.10 and 3.13, plus both UI jobs. See
    `docs/audit/PHASE5_RESEARCH_VALIDATION.md`; the separate Pillow security
    finding remains open.
13. **Optional UI dependency advisory.** The installed Streamlit UI extra
    brings affected Pillow 13.0.0. The upstream fix is merged, but the
    13.1.0 PyPI release endpoint still returned 404 on 2026-12-30; the
    upstream milestone schedules the release for 2027-01-02. Application
    source does not import Pillow/ImageMath and accepts text/Markdown, but the
    vulnerable optional dependency remains a release finding until a
    compatible release is published and verified.
14. **Rights inventory is incomplete.** The repository has no project license.
    The pinned MiniLM model card says Apache-2.0, and the synthetic pilot
    records generated text and hashes, but project/dataset authorship,
    contributor authority, and redistribution terms still require maintainer
    confirmation. See `docs/audit/SOURCE_RIGHTS_INVENTORY.md` and
    `docs/audit/MAINTAINER_SOURCE_RIGHTS_CHECKLIST.md`.
