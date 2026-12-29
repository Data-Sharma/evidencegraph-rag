# Test and build report

## Current local results

The Phase 2 baseline completed with **93 passed** on Windows/Python 3.13.7.
The Phase 3 full suite completed with **101 passed**. Coverage.py reports
**88.2% statement coverage**, **75.4% branch coverage**, and **85.5% combined
coverage**; these are distinct measures. Ruff check, Ruff format check, and
`mypy src` passed. The full test run after upgrading FastAPI to 0.170.2 emitted
no OpenTelemetry deprecation warning.

Additional validation:

- The optional Streamlit extra is installed in the local development
  environment. Seven Streamlit AppTest cases cover answer states, citations,
  request timeout, upload error, and deletion. They use mocked HTTP responses;
  no browser-based end-to-end run was performed.
- Gitleaks 8.30.1 scanned all available Git refs with full redaction and found
  no leaks. The official archive SHA-256 matched the verified digest in the
  security report.
- `python -m build` and `python -m twine check --strict` passed on the final
  code commit. The final wheel installed in a fresh external venv; all three
  CLI help commands and the live Uvicorn API workflow passed.
- Three real semantic benchmark reruns used the locally cached, pinned model
  with Hub/Transformers offline mode enabled. They recorded the final commit,
  clean worktree, corpus/question hashes, model/revision, runtime/dependency
  versions, CPU device, cache counts, and elapsed time. Cache hit/miss counts
  were 40/0, 6/0, and 11/0; full-run times were 70.80, 20.88, and 19.73
  seconds.
- Three answerability evaluations exercised the application service path.
  Their outputs are separate from retrieval baselines; all seven
  labeled-unanswerable examples remained non-abstaining.
- `pip-audit` found one known advisory in optional UI dependency Pillow
  13.0.0 (CVE-2026-137940); no fixed version was listed. This is not a clean
  environment-wide dependency audit.

## Coverage and limits

The measured line/branch/combined totals are 88.2%/75.4%/85.5%. Individual
critical-module line coverage is: answerability evaluation 98.2%, API 91.1%,
evaluation 89.8%, retrieval 92.8%, service 100%, semantic retrieval 91.2%,
embedding index 60.9%, and semantic error analysis 37.6%. Low coverage in the
last two modules remains visible and was not addressed with superficial tests.
Only Windows/Python 3.13.7 ran locally; the Python 3.10/Linux CI matrix has not
been observed remotely.

The default FastAPI dependency range remains `>=0.110`; the local validation
environment was upgraded to 0.170.2, whose app construction no longer emitted
the prior telemetry deprecation. The `dev` extra now includes `httpx2` for the
current FastAPI TestClient while retaining `httpx` for older supported
versions. No lower-bound compatibility claim is made.
