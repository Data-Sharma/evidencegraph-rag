# Observability and SLOs

Query telemetry records request count, retrieval duration, evidence coverage,
and response state. It deliberately omits question text and passage contents
from ordinary metrics labels to avoid high-cardinality sensitive data.

The query service objective is 99.5 percent successful responses per calendar
month. A retrieval latency alert fires when p95 exceeds 1.5 seconds for two
consecutive five-minute windows. A separate worker alert fires when the oldest
pending job is more than 20 minutes old.

These service indicators describe reliability and latency, not whether a
retrieved passage is actually relevant. Relevance is measured by the offline
retrieval benchmark.
