# Retrieval Safety Boundaries

The candidate budget is enforced before evidence formatting, while collection
authorization is enforced before candidate retrieval. A passage from another
collection is not eligible for citation even if its text has a high similarity
score.

The semantic index stores normalized vectors and model metadata. A cache entry
with a different passage hash or model revision is ignored and recomputed
offline. Query vectors are never written into the document embedding cache.

A relevance score is not a confidence score for an answer. The answer layer
must preserve passage identifiers and may abstain when evidence coverage is
insufficient. Retrieval safety checks do not change lexical or semantic
ranking.
