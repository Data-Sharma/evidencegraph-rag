# Alpha release checklist

**Verdict: blocked; do not publish or expose as a network service.**

## Verified locally

- [x] Existing Phase 2 test baseline reproduced before Phase 3 changes.
- [x] Focused and full test suites, Ruff, mypy, and Bandit run locally.
- [x] Existing benchmark inputs and historical result paths preserved.
- [x] Semantic results identify a pinned model revision and cache statistics.
- [x] Phase 5 service-path baseline reproduced without changing its datasets
      or labels.
- [x] A 30-record provenance-backed provisional pilot, separate blank blind
      reviewer copies, deterministic validation, and separate adjudication
      workflow validate; the reserved test split was not scored.
- [x] Full local suite: 129 passed; 87.76% statement, 76.86% branch, 85.05%
      combined coverage. Ruff, mypy, Bandit, pip check, build, and strict
      Twine validation passed.
- [x] Prior Phase 3 installed-wheel lifecycle smoke test recorded separately;
      the Phase 5 package build and strict Twine check also passed.
- [x] Streamlit AppTest exercises mocked answer states, citations, timeout,
      upload failure, and document deletion.
- [x] Security and reporting limitations are documented.

## Release blockers

- [ ] Independently adjudicated answer-correctness/abstention dataset and
      documented source provenance/licensing.
- [ ] Complete blind human review/adjudication of the v2 pilot; create a
      separately controlled final test set before any performance claim.
- [ ] Reassess the answerability tradeoff on independently reviewed examples;
      the provisional MiniLM threshold is not a production policy.
- [ ] Maintainer decision and rights review for a project license. No license
      is added by this checklist.
- [ ] Confirm private vulnerability-reporting contact/configuration.
- [x] Observe every remote CI job for the review-workflow commit: all six
      core/UI jobs passed in both push and PR runs; both security jobs failed
      only on the documented Pillow advisory.
- [ ] Review low-coverage critical modules, especially
      `embedding_index.py` and `semantic_error_analysis.py`.
- [ ] Resolve or formally accept the Pillow 13.0.0 advisory in the optional UI
      extra before calling the full dependency environment clean. The fix is
      merged upstream; Pillow 13.1.0 is scheduled for 2027-01-02 but was not
      published on the 2026-12-30 check.
- [ ] Approve release notes and citation metadata after contributor and
      publication details are verified.
- [ ] Add authentication, isolation, and deployment hardening before any
      untrusted-network exposure.

## Reproduction commands

From a clean checkout with Python 3.10+ and the development tools installed:

```powershell
python -m pip install -e ".[dev,ui]"
python -m pytest --cov=src/evidencegraph --cov-branch --cov-report=term-missing
python -m ruff check .
python -m ruff format --check .
python -m mypy src/evidencegraph
python -m bandit -r src
python -m pip_audit --local --skip-editable --progress-spinner off
python -m pip check
python -m build --outdir <fresh-temporary-directory>
python -m twine check --strict <built-wheel-and-sdist>
```

The current pip-audit command reports Pillow 13.0.0 / CVE-2026-137940 in the
optional UI environment; this is a documented unresolved advisory, not a
passing security scan. For semantic evaluation, install the optional
`semantic` extra separately and ensure the pinned model revision is already
cached. Evaluation is configured offline-only, uses a new result path, refuses
to overwrite an existing result, and does not score the reserved test split.
