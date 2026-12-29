# Phase 2 traceability matrix

Statuses:

- **PASS**: the scoped check completed and the stated requirement is met.
- **PARTIAL**: implementation or evidence exists, but an explicit limitation
  remains.
- **FAIL**: the measured application behavior does not meet the intended
  outcome.
- **BLOCKED**: requires a maintainer decision or a capability not present.
- **NOT RUN**: no local or remote evidence was produced.

| Work item | Status | Evidence and remaining limit |
|---|---|---|
| Explicit application answerability evaluation | PASS | `answerability_evaluation.py` exercises `EvidenceGraphService.ask()`; produces an abstention-positive confusion matrix, per-question states, citation proxies, denominators, dataset hashes, runtime metadata, and safe output naming. |
| Correct abstention on labeled-unanswerable examples | FAIL | All 7 unanswerable questions across development, held-out, and hard-negative sets returned `unassessed` non-abstaining responses. No false-positive abstentions were observed. |
| Factual correctness, selective risk, and claim support | BLOCKED | No entailment verifier or independently adjudicated claim-correctness annotations exist; these metrics remain `null`. |
| Default semantic-model identity and cache separation | PASS | New default runs pin model revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. Cache keys include passage text hash, model/revision, dimension, device, normalization version, and encoder settings. |
| Four-method retrieval reruns | PASS | New pinned real-model outputs cover BM25, token overlap, hybrid, and semantic on the unchanged datasets. The real model ran offline from the existing snapshot; repeat hard-negative preparation produced 11 cache hits and 0 misses. |
| Preservation of historical inputs and results | PASS | Development/held-out questions, relevance labels, existing baseline JSON files, and prior diagnostic outputs were not edited or overwritten. New result names are used. |
| Frontend document management and request errors | PASS | Streamlit AppTest exercised list, delete, and simulated API connection failure in an isolated UI environment; no uncaught exceptions occurred. |
| Test, lint, type, and coverage checks | PASS | The pre-Phase-3 baseline had 93 passing tests. Coverage.py reports 88.0% statement coverage, 75.4% branch coverage, and 85.3% combined coverage; the previous "85% branch-inclusive" label was incorrect. No minimum is enforced by project configuration. |
| FastAPI/OpenTelemetry deprecation | PASS | Local FastAPI was upgraded from 0.162.0 to 0.170.2; the full test suite completed without the prior warning. The project still declares a broad `fastapi>=0.110` range, so no compatibility claim is made for every allowed version. |
| Distribution packaging | PASS | Built sdist and wheel, passed `twine check --strict`, and installed the wheel in a fresh temporary environment; API import and evaluation CLI smoke checks passed. |
| Evaluation annotation format | PASS | Added a JSON Schema and guide; schema validation passed for all 64 existing question records. Benchmark input files were not edited. |
| Git-history secret scan | PASS | Official Gitleaks 8.30.1 scanned all available refs with 100% redaction and found no findings. Ignored local files and external copies were outside scope. |
| Untrusted-network deployment | BLOCKED | Authentication, authorization, tenant isolation, rate limits, encryption, malware scanning, and deployment hardening remain absent. Keep the service local-only. |
| Independent human relevance/answer review | PARTIAL | The existing review template is blank and no independent human agreement is claimed. |
| Remote CI / Linux / Python 3.10 execution | NOT RUN | The branch was not pushed; only Windows/Python 3.13.7 was run locally. |
| License and public release authorization | BLOCKED | No license or release decision was made; maintainer authorization is required. |

The answerability results and pinned retrieval metrics are described in
[`BENCHMARK_COMPARISON.md`](BENCHMARK_COMPARISON.md). Remaining safety and
research limits are listed in
[`REMAINING_ISSUES.md`](REMAINING_ISSUES.md).
