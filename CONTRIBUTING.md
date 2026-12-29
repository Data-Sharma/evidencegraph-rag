# Contributing

## Local setup

Use Python 3.10 or later and install only the development extra:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

The ordinary test suite uses fake encoders and does not download a model. Do
not add embedding generation to API startup or ordinary retrieval.

Frontend tests require the optional UI extra and are run explicitly:

```powershell
python -m pip install -e ".[dev,ui]"
python -m pytest -W error::ResourceWarning tests/test_frontend.py
```

## Validation

Before submitting a change, run:

```powershell
python -m pip check
ruff check .
ruff format --check .
mypy src/evidencegraph
python -m pytest -W error::ResourceWarning --cov=src/evidencegraph --cov-report=term-missing
python -m pip wheel --no-deps --wheel-dir dist .
```

For changes to evaluation, keep benchmark inputs immutable, write new results
to a new path, and report the exact corpus and question set. Real-model runs
must be explicitly requested; automated tests should use fake encoders.
New JSONL question records should follow
[`evaluation/question.schema.json`](evaluation/question.schema.json) and the
independence and label-review safeguards in
[`docs/ANNOTATION_GUIDE.md`](docs/ANNOTATION_GUIDE.md).
Before preparing a release, review the
[`alpha checklist`](docs/audit/ALPHA_RELEASE_CHECKLIST.md) and
[`security reporting policy`](SECURITY.md).

## Change boundaries

Keep retrieval, evidence assessment, and generation responsibilities distinct.
The deterministic `dense` retriever is token overlap, not an embedding model.
Do not mark evidence verified without an actual verification mechanism, and
do not expose the local single-user API to untrusted networks.
