# API

- `GET /health` reports service status and provider mode.
- `GET /documents` lists indexed documents.
- `POST /documents` accepts a UTF-8 `.txt` or `.md` multipart upload.
- `DELETE /documents/{document_id}` removes a document and its passages.
- `POST /ask` accepts `{ "question": "..." }` and returns answer, citations, graph, state, and diagnostics.
- `GET /graphs/{question_id}` returns the persisted graph snapshot.

