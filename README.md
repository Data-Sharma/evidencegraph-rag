# EvidenceGraph RAG

EvidenceGraph RAG is an offline-first document question-answering prototype that treats retrieval as evidence acquisition. It combines BM25 lexical retrieval, deterministic token overlap, query-aware planning, bounded second-pass retrieval, evidence states, citations, and an inspectable evidence graph.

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

For the optional Streamlit UI, install `python -m pip install -e ".[ui]"`, keep the API running, and run `streamlit run frontend/streamlit_app.py`. The UI lists and deletes indexed documents and reports API connection failures without crashing.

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

Responses keep evidence availability separate from answerability. The evidence state still describes retrieval assessment; `answerability_assessment` describes conservative offline requirement checks, and `abstained` reports the response decision. Retrieved passages, citations, and graph data remain available when the system abstains. Any extracted answer is marked unverified: the verifier is deterministic lexical logic, not an entailment or factual-verification model.

## Development

```powershell
pytest
ruff check .
ruff format --check .
```

The local SQLite database is created under `data/` and is ignored by git. This is a local, single-user prototype intended for trusted local use; it has no authentication, tenant isolation, rate limiting, encryption at rest, or malware scanning. Do not expose it directly to untrusted networks.

See [SECURITY.md](SECURITY.md) for private vulnerability reporting guidance.
Do not include credentials or private document content in public issues.

For a reproducible local request walkthrough, see [docs/DEMO.md](docs/DEMO.md).

## Design and limitations

- The default retrieval backend is dependency-free and deterministic. `sentence-transformers` is an optional dependency used only by the explicit embedding-index and semantic-evaluation workflows; it is not invoked during API startup or ordinary retrieval.
- The default `sentence-transformers/all-MiniLM-L6-v2` configuration pins revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. Semantic evaluation can be run with `python -m evidencegraph.evaluation --semantic --documents evaluation\heldout\documents --questions evaluation\heldout\questions.jsonl --cache data\embeddings-heldout.db --output data\results\semantic-run.json`. It uses the real configured model and may download it if it is not cached.
- The answerability policy and its limitations are documented in [docs/ANSWERABILITY.md](docs/ANSWERABILITY.md). A service-path report is available with `python -m evidencegraph.answerability_evaluation --documents evaluation\heldout\documents --questions evaluation\heldout\questions.jsonl --output data\results\answerability-heldout-new.json`. Use a new output path; the report measures answer-versus-abstain behavior and citation proxies, not factual correctness.
- The mock generator quotes selected passages and does not claim that lexical overlap proves truth.
- PDF parsing, hosted model calls, cross-encoder reranking, and a production access-control layer are not enabled in this baseline.
- Research claims and evaluation definitions are recorded in [docs/RESEARCH.md](docs/RESEARCH.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and [docs/EVALUATION.md](docs/EVALUATION.md).
