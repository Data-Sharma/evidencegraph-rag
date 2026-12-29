# Remaining issues

## Release and security

1. **Not safe for untrusted network deployment.** Authentication,
   authorization, tenant isolation, rate limiting, encryption at rest, malware
   scanning, and deployment hardening do not exist. Keep this local-only.
2. **License decision pending.** Do not add a license without maintainer
   authorization. The project is not ready for a public release on this basis.
3. **Phase 5 remote CI follow-up pending.** The first Phase 5 commit exposed a
   Windows-CRLF/Linux-LF source hash mismatch in both Ubuntu core jobs. The
   manifest and validator now normalize line endings and include a regression
   test; the follow-up commit's full remote matrix must pass before this item
   can be closed. Security jobs continue to fail only on Pillow 13.0.0 /
   CVE-2026-137940.
4. **History scan has bounded scope.** Gitleaks 8.30.1 scanned all available
   Git refs with redaction and found no findings. Ignored local files and
   external copies were not certified.

## Correctness and research

5. **No factual verification component.** A deterministic offline heuristic
   now separates answerability and abstention from evidence state. It is not
   an entailment verifier; emitted claims remain `not_performed` for factual
   verification and are never marked verified.
6. **Answerability validation is not independent.** A 30-record synthetic
   development/validation/test pilot and two review worksheets now exist.
   All labels are agent-generated provisional annotations; no human decision
   or agreement is recorded. The test split is unscored but visible in the
   repository, so it is not sealed or independently controlled.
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
11. **Coverage is not enforced.** The current 119-test suite reports 89.06%
    statement, 77.51% branch, and 86.30% combined coverage. The project has no
    configured minimum; `embedding_index.py` and `semantic_error_analysis.py`
    remain below earlier critical-module goals.
12. **Cross-platform Phase 5 matrix pending.** Local validation used Windows/
    Python 3.13.7. The first remote Linux core matrix failed on source
    line-ending hashes; the cross-platform normalization fix is awaiting its
    own remote run.
13. **Optional UI dependency advisory.** The installed Streamlit UI extra
    brings affected Pillow 13.0.0. The official advisory still lists no patched
    version, and PyPI currently lists 13.0.0 as latest. Application source
    does not import Pillow/ImageMath and accepts text/Markdown, but the
    vulnerable optional dependency remains a release finding.
14. **Rights inventory is incomplete.** The repository has no project license.
    The pinned MiniLM model card says Apache-2.0, and the synthetic pilot
    records generated text and hashes, but project/dataset authorship,
    contributor authority, and redistribution terms still require maintainer
    confirmation. See `docs/audit/SOURCE_RIGHTS_INVENTORY.md`.
