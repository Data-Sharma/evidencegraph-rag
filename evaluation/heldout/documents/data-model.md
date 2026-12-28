# Data Model

Each document belongs to exactly one collection and has an immutable ingestion
identifier. Replacing a source file creates a new document version while
preserving the prior version for audit lookup. A passage stores its document
version, character offsets, and zero-based chunk position.

Collection grants are represented separately from documents so that revoking a
grant does not rewrite provenance. Deletion is a two-phase operation: the
document is first marked pending deletion, then the worker removes source
objects,
passages, and derived embeddings. Audit records remain after content deletion.

The query record stores the normalized question, selected collection IDs, and
retrieval diagnostics. It does not store a generated answer as evidence; answer
citation records refer back to passage IDs and document versions.
