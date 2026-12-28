# EvidenceGraph RAG

EvidenceGraph RAG is an offline-first document question-answering service that treats retrieval as evidence acquisition. It combines BM25 lexical retrieval, a deterministic semantic-overlap fallback, query-aware planning, bounded second-pass retrieval, evidence states, citations, and an inspectable evidence graph.

## Quick start

Requires Python 3.10+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
uvicorn evidencegraph.api:app --reload
```

Open `http://127.0.0.1:8000/docs`. Upload `.txt` or `.md` documents with `POST /documents`, then ask questions with `POST /ask`.

The default `mock`/offline mode needs no API key. It returns evidence excerpts rather than pretending to have an unconfigured hosted model. A hosted provider can be added behind the generation boundary without changing retrieval or provenance.

For the optional Streamlit UI, install `python -m pip install -e ".[ui]"`, keep the API running, and run `streamlit run frontend/streamlit_app.py`.

To explicitly build the learned-embedding cache (requires the optional semantic
dependency and may download the configured model), run:

```powershell
.\.venv\Scripts\python.exe -m evidencegraph.embedding_index `
  --data-dir data --cache data\embeddings.db
```

Embedding generation is never run during API startup or ordinary retrieval.

## API examples

```powershell
curl.exe -F "file=@examples\sample_documents\operations.md" http://127.0.0.1:8000/documents
curl.exe -H "Content-Type: application/json" -d '{"question":"What is the EvidenceGraph retention period?"}' http://127.0.0.1:8000/ask
```

Responses include an evidence state, real passage identifiers, document metadata, graph nodes/edges, retrieval plan, round count, and coverage diagnostics. `sufficient`, `partial`, and `insufficient` are explicit; insufficient questions abstain.

## Development

```powershell
pytest
ruff check src tests
```

The local SQLite database is created under `data/` and is ignored by git. This is a local, single-user prototype: it has no authentication or tenant isolation.

## Design and limitations

- The semantic backend is intentionally dependency-free and deterministic. `sentence-transformers` is an optional future adapter, not required for the demo.
- The mock generator quotes selected passages and does not claim that lexical overlap proves truth.
- PDF parsing, hosted model calls, cross-encoder reranking, and a production access-control layer are not enabled in this baseline.
- Research claims and evaluation definitions are recorded in [docs/RESEARCH.md](docs/RESEARCH.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and [docs/EVALUATION.md](docs/EVALUATION.md).
