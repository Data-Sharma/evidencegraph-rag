# Security report

## Implemented protections and evidence

- Uploads are restricted to UTF-8 `.txt`/`.md`, bounded by configuration, and
  read with a one-byte overflow check. Request-body size is also capped before
  multipart parsing; filenames are reduced to a basename.
- Questions are bounded by Pydantic. Invalid providers/models fail at startup.
- Retrieved document text is untrusted input; the offline formatter quotes
  excerpts and does not execute or trust embedded instructions.
- No entailment verifier exists. Responses use an unassessed evidence state
  and do not claim verification.
- Delete removes document/passages, graphs that reference those passages, and
  matching cache rows found under the configured data directory.
- Bandit scanned project source: no findings after the two B101 assertions
  were removed/replaced.
- The first installed-environment pip-audit run reported 44 advisory rows
  affecting `filelock`, `opentelemetry-api`, `pip`, and `transformers`.
  Upgrading the installed packages removed the findings; the final scan
  reported no known vulnerabilities. The editable project itself was skipped
  because it is not a published distribution.

The upload, deletion, and evidence-state details are documented in
[SECURITY.md](../SECURITY.md).

## Explicitly not ready

This is a trusted-local, single-user prototype. It has no authentication,
authorization, tenant isolation, rate limiting, encryption at rest, malware
scanning, or hardened network deployment. Do not expose it to untrusted
networks. Deletion is not forensic erasure: WAL/journal files, backups,
snapshots, copies, and caches outside the data directory may retain content.

No secrets were printed. `.env` patterns are ignored by Git, but no dedicated
history-wide secrets scanner was run; this report does not certify that Git
history or local ignored files contain no credentials.

## Dependency scope

The audit covered the installed local environment (including the semantic
extra and development tools; the UI extra was not installed), not a lockfile;
the project has no lockfile and dependencies are ranges. A later fresh
resolution can change.
The installed versions after remediation were pip 26.3.1, filelock 4.7.0,
opentelemetry-api 1.46.2, and transformers 5.27.1; these versions are not
locked in project metadata. CI now audits a fresh `dev,semantic` installation.
The chosen package license is also unresolved and requires maintainer
authorization.
