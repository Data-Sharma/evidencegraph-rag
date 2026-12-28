# Architecture

The service has five bounded stages: ingestion/chunking, hybrid retrieval, query planning, evidence assessment/graph construction, and grounded response formatting. SQLite persists documents, passages, and serialized graph snapshots. Stable document hashes and `document_id:position` passage IDs make citations traceable.

The planner uses deterministic signals for factual, exact, temporal, and comparison questions. Complex questions may receive one additional pass over subquestions, capped by `max_rounds`, `top_k`, and a candidate budget. No retrieved text is executed as code or treated as an instruction.

The baseline's "dense" method is a deterministic token-set cosine fallback so ordinary tests work offline. The opt-in `SemanticRetriever` is a separate learned-embedding path over the SQLite-prepared vectors; it does not replace or silently fall back to the baseline methods. The initial implementation prepares the full corpus into memory for each search, which is suitable only for small corpora. A production deployment should add a separately configured vector index and cross-encoder reranker, then compare them through the evaluation harness rather than silently replacing scores.
