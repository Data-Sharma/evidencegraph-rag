# Alpha release checklist

**Verdict: blocked; do not publish or expose as a network service.**

## Verified locally

- [x] Existing Phase 2 test baseline reproduced before Phase 3 changes.
- [x] Focused and full test suites, Ruff, mypy, and Bandit run locally.
- [x] Existing benchmark inputs and historical result paths preserved.
- [x] Semantic results identify a pinned model revision and cache statistics.
- [x] Package build, strict Twine check, and installed-wheel smoke tests (see
      the Phase 3 report for actual exit codes and environment details).
- [x] Streamlit AppTest exercises mocked answer states, citations, timeout,
      upload failure, and document deletion.
- [x] Security and reporting limitations are documented.

## Release blockers

- [ ] Independently adjudicated answer-correctness/abstention dataset and
      documented source provenance/licensing.
- [ ] Evidence-based development/validation workflow for abstention; final
      test set must remain untouched until the policy is frozen.
- [ ] Maintainer decision and rights review for a project license. No license
      is added by this checklist.
- [ ] Confirm private vulnerability-reporting contact/configuration.
- [ ] Observe the CI matrix on a committed remote revision.
- [ ] Review low-coverage critical modules, especially
      `embedding_index.py` and `semantic_error_analysis.py`.
- [ ] Resolve or formally accept the no-fix-yet Pillow 13.0.0 advisory in the
      optional UI extra before calling the full dependency environment clean.
- [ ] Approve release notes and citation metadata after contributor and
      publication details are verified.
- [ ] Add authentication, isolation, and deployment hardening before any
      untrusted-network exposure.

## Reproduction commands

From a clean checkout with Python 3.10+ and the development tools installed:

```powershell
python -m pip install -e ".[dev]"
python -m pytest --cov=src/evidencegraph --cov-branch --cov-report=term-missing
ruff check .
ruff format --check .
mypy src
python -m bandit -r src
python -m pip_audit --local
python -m pip check
python -m build
python -m twine check --strict dist/*
```

Real semantic evaluation is opt-in and can require a model download. Use the
pinned model revision and a new output path; never overwrite historical
results. The report's commands use cached-model/offline runs when available.
