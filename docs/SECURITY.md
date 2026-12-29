# Security

Uploads are restricted to UTF-8 `.txt` and `.md` files, bounded by `EVIDENCEGRAPH_MAX_UPLOAD_MB` (1–100 MiB), and sanitized to a basename without path separators. The HTTP request body is capped before multipart parsing, and the route reads no more than the configured file limit plus one byte. Empty and invalid UTF-8 documents are rejected. Content is stored locally in SQLite. Questions are length-validated by Pydantic and errors avoid returning internal paths.

Retrieved content is untrusted data. The offline generator quotes it and does not execute instructions found in documents. It marks evidence as unassessed and does not claim verification because no entailment checker is implemented. No hosted provider is currently implemented; unsupported provider/model settings fail at startup.

Document deletion removes its document and passage rows, graph snapshots containing those passages, and matching local embedding-cache rows discovered under the configured data directory. This is application-level deletion, not forensic erasure: SQLite journals/WAL files, filesystem snapshots, backups, copied databases, and external backups may retain prior bytes. Caches stored outside the data directory require separate handling.

This application is single-user and intended only for trusted local use. Authentication, authorization, tenant isolation, rate limiting, encryption at rest, malware scanning, and network deployment hardening are not implemented. Do not expose it directly to untrusted networks.

