# Architecture

The service has bounded stages for ingestion/chunking, lexical retrieval, query planning, evidence assessment/graph construction, and excerpt formatting. SQLite persists documents, passages, and serialized graph snapshots. Stable document hashes and `document_id:position` passage IDs make citations traceable.

The planner uses deterministic signals for factual, exact, temporal, and comparison questions. Complex questions may receive one additional pass over subquestions, capped by `max_rounds`, `top_k`, and a candidate budget. No retrieved text is executed as code or treated as an instruction.

The baseline's `dense` method is deterministic token-set cosine overlap, not learned embeddings. The opt-in `SemanticRetriever` is a separate learned-embedding path over SQLite-prepared vectors; it does not replace or silently fall back to the baseline methods. The initial implementation prepares the full corpus into memory for each search and is suitable only for small corpora.

Evidence coverage is lexical-only. A nonempty retrieval result is `unassessed`; no entailment or factual verification mechanism is implemented. Response claims are not marked verified. The API remains a trusted-local, single-user prototype, not a network-hardened multi-user service.
