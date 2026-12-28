# Worker Failure Handling

The extraction worker marks a job `blocked` after the fourth failed attempt.
Malformed UTF-8 and archive-bomb detection are terminal failure categories;
transient object-store timeouts are retried. A blocked job is visible to
operators and is not silently requeued.

Embedding preparation is a separate worker phase. If the configured model
revision is unavailable, the phase records `model_unavailable` and leaves the
document indexed lexically. This fallback preserves lexical search but does
not claim that semantic vectors exist.

The worker owns retry state and dead-letter placement. The API only reports the
current document status and does not perform extraction retries.
