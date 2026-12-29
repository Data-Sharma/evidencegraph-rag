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
- A prior Gitleaks 8.30.1 history scan found no findings. A new scan after the
  Phase 3 local commits is pending.
- A prior build, strict Twine check, wheel install, API import, and CLI smoke
  check passed. The requested final rebuild and fresh-wheel API workflow check
  are pending.
- Three real semantic benchmark runs used the locally cached,
  revision-pinned model in offline mode. New outputs include dataset hashes,
  code/runtime metadata, configuration, dependency versions, hardware
  architecture, latency, and cache counts. A repeat hard-negative run had
  11 cache hits and 0 misses.
- Three answerability evaluations used the current application service path.
  Their outputs are separate from retrieval baselines and include dataset
  hashes and worktree state.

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
the prior telemetry deprecation. No lower-bound compatibility claim is made.
