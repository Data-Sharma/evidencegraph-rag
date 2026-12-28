# Security

Uploads are restricted to UTF-8 `.txt` and `.md` files, bounded by `EVIDENCEGRAPH_MAX_UPLOAD_MB`, and sanitized to a filename without path separators. Content is stored locally in SQLite. Questions are length-validated by Pydantic and errors avoid returning internal paths.

Retrieved content is untrusted data. The offline generator quotes it and does not execute instructions found in documents. A hosted provider must be configured explicitly and should receive only the selected evidence under a trusted system prompt. This application is single-user and local: authentication, tenant isolation, encryption at rest, rate limiting, and malware scanning are not implemented.

