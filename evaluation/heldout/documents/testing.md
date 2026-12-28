# Testing Policy

Unit tests cover tokenization, identifier validation, cache invalidation, and
metric calculations without network access. Integration tests use a temporary
database and a fake embedding encoder with predictable vectors. They verify
that a repeated indexing run performs no unnecessary document encoding.

Release tests load a fixed corpus and question file from version control. Every
answerable question has passage-level relevance labels reviewed by a researcher;
unanswerable questions have an empty label set. Benchmark results are stored as
new artifacts rather than replacing earlier runs.

Load tests use synthetic traffic and are not retrieval-quality evaluations.
They measure throughput and tail latency only. A passing load test cannot
establish that a retrieved passage supports the question.
