# Baseline report

## Snapshot

- Repository: `Data-Sharma/evidencegraph-rag`
- Starting revision: `3cfc991ed797755d55f7b03523320eb7fdb5a145` on `main`
- Starting worktree: clean
- Audit branch: `fix/comprehensive-audit`
- Local runtime: Windows, Python 3.13.7
- Project minimum: Python 3.10 (`pyproject.toml`)

## Architecture found

The application is a local FastAPI service, backed by SQLite documents,
passages, and graph snapshots. The actual ASGI entry point is
`evidencegraph.api:app`; the installed CLI points to `evidencegraph.cli:main`.
The request path uses BM25, deterministic token-set overlap (named `dense` in
the retrieval API), reciprocal-rank hybrid fusion, query planning, optional
second-pass retrieval, evidence graph construction, and an offline excerpt
formatter. The learned Sentence Transformers encoder, SQLite vector cache,
offline index builder, and cosine semantic retriever are separate opt-in
components; they do not participate in API startup or ordinary retrieval.

There is no factual entailment/verification component. Evidence must not be
described as verified. See [ARCHITECTURE.md](../ARCHITECTURE.md) and
[SECURITY.md](../SECURITY.md).

## Initial validation

- `python -m pip check`: passed.
- `python -m pytest -v`: 57 passed.
- `ruff check src tests`: passed.
- `ruff check .`: failed on the existing import order in
  `frontend/streamlit_app.py`.
- `ruff format --check .`: 21 Python files were not formatted.
- Coverage, mypy/pyright, Bandit, and pip-audit were initially unavailable.
- No `.github` workflow, Dependabot configuration, or license file existed.

Initial development, held-out, and hard-negative lexical/semantic measurements
were written to new `data/results/audit-baseline-*` paths. Their values and
the post-fix comparison are recorded in
[BENCHMARK_COMPARISON.md](BENCHMARK_COMPARISON.md). Historical benchmark
outputs and evaluation fixtures were not edited.
