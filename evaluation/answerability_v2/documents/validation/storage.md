# Validation storage and upload policy

Production metadata is stored in PostgreSQL 16.
Original uploaded files are stored in an S3-compatible object store.
Signed upload links expire 15 minutes after they are issued.
When a document fingerprint changes, the indexer recomputes its document vector.
