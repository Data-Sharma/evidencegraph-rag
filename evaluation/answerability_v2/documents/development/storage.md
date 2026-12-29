# Development storage policy

The local service stores document metadata and indexed passages in SQLite.
Deleting a document removes its indexed passages in the same transaction.
The development backup restore interval has not been specified.
