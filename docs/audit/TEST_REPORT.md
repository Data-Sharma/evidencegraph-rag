# Test and build report

## Local results

The final local suite completed with **71 passed** and **82% line coverage**
on Windows/Python 3.13.7. `ResourceWarning` was treated as an error; no
unclosed-connection warnings remained after closing the test SQLite
connections. Pytest reported one dependency deprecation warning from
FastAPI/OpenTelemetry (`opentelemetry._logs`), not project code.

Checks exercised during the audit:

- Full pytest suite with `pytest-cov`; coverage was 82% before the final
  one-test addition.
- `ruff check .` and `ruff format --check .`.
- `mypy src/evidencegraph` (25 source files, no issues).
- `python -m pip check`.
- Bandit over `src` (no findings after replacing two assertions).
- `pip-audit --local --skip-editable --progress-spinner off` (no known
  vulnerabilities after updating vulnerable installed tooling/runtime
  packages).
- Wheel build with `python -m pip wheel --no-deps --wheel-dir dist .`.
- API import and CLI help smoke checks.
- Actual Sentence Transformers model metadata/query smoke check. The optional
  Streamlit executable was not installed, so no UI runtime smoke test was run.
- Real-model semantic benchmark and repeat-run cache checks described in
  [BENCHMARK_COMPARISON.md](BENCHMARK_COMPARISON.md).

The audit tooling (`pytest-cov`, mypy, Bandit, pip-audit) is available through
the development/CI setup where appropriate; no semantic model is used in
ordinary tests. Mypy reported no issues in 25 source files.

## Limits

Only Windows/Python 3.13.7 ran locally. The Python 3.10 and Linux matrix is
configured in CI but has not yet been observed on GitHub. Coverage has no
enforced minimum. No performance distribution (p50/p95), load test, or
multi-user concurrency test was run. A third-party OpenTelemetry deprecation
warning remains in the current dependency environment.
