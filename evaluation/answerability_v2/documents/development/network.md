# Development request and worker behavior

The API gateway returns HTTP 504 when a query exceeds a 45-second deadline.
A worker may retry a failed extraction three times before marking the job failed.
When the ingestion worker is paused, pending jobs remain in the durable queue.
The SQLite maintenance command waits 30 seconds for its database lock.
