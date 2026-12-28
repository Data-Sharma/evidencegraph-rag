# Deployment Runbook

The service is deployed as two containers: an API container and a worker container.
The API container is stateless and reads its database connection string from the
`EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document
extraction and embedding preparation from a durable queue.

Production deployments use PostgreSQL 15 for metadata and an object store for
uploaded source files. A deployment is considered ready only after the database
migration check and the worker health check both succeed. Rolling updates keep
the previous API revision available until the new revision passes its readiness
probe.

The worker's retry policy allows four attempts with exponential delays of 10, 30,
90, and 270 seconds. A failed extraction is placed in a dead-letter queue with
the document identifier and failure category. Retrying a job is safe because
the ingestion key is idempotent.
