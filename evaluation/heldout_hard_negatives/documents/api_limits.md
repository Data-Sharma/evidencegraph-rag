# API Limits and Timeouts

The public query endpoint accepts at most 32 retrieved candidates and rejects a
request when the serialized question exceeds 8 KiB. A single query may run for
up to 45 seconds; the gateway returns HTTP 504 when that deadline expires.
These limits apply to query serving and are independent of document ingestion.

The upload endpoint accepts files up to 100 MiB and uses a separate 10-minute
client timeout. Upload size and query candidate limits are intentionally
different because extraction and retrieval have different resource profiles.

When the candidate limit is reached, the retriever truncates the ranked
candidate list before evidence formatting. It does not imply that the omitted
passages were irrelevant; it is a serving budget.
