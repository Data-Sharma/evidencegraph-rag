# Security report

## Implemented protections and evidence

- Uploads are restricted to UTF-8 `.txt`/`.md`, bounded by configuration, and
  read with a one-byte overflow check. Request-body size is also capped before
  multipart parsing; filenames are reduced to a basename.
- Questions are bounded by Pydantic. Invalid providers/models fail at startup.
- Retrieved document text is untrusted input; the offline formatter quotes
  excerpts and does not execute or trust embedded instructions.
- A deterministic offline answerability heuristic now checks lexical
  requirements, numeric details, selected entity slots, and simple
  yes/no-polarity conflicts. It does not establish entailment or factual
  correctness; emitted claims remain unverified and
  `factual_verification=not_performed`.
- Delete removes document/passages, graphs that reference those passages, and
  matching cache rows found under the configured data directory.
- Bandit scanned project source: no unsuppressed findings after the two B101
  assertions were removed/replaced. The evaluation metadata's Git commands use
  shell-free fixed argument arrays, a PATH-resolved executable, and a
  five-second timeout; timeouts and command failures are represented by
  explicit provenance error codes. Rule-specific B603 suppressions cover only
  those read-only provenance calls. Bandit reports three rule-specific
  suppressions including B404 for the subprocess module import.
- Gitleaks 8.30.1 scanned all available Git refs using `--log-opts=--all`
  and `--redact=100`: no findings. Its official Windows x64 release archive
  matched SHA-256
  `d29144deff3a68aa93ced33dddf84b7fdc26070add4aa0f4513094c8332afc4e`.
- The first installed-environment pip-audit run reported 44 advisory rows
  affecting `filelock`, `opentelemetry-api`, `pip`, and `transformers`.
  Upgrading the installed packages removed the findings; the final scan
  reported no known vulnerabilities. The editable project itself was skipped
  because it is not a published distribution.
- The final Phase 3 pip-audit run, after installing the optional UI extra,
  found Pillow 13.0.0 affected by CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9.
  GitHub's advisory marks versions through 13.0.0 affected and lists no
  patched release. On 2026-12-30, `Pillow/13.1.0` still returned 404 from
  PyPI. The fix commit `f1d7ae17507a9131ee5f7599dd045a6ef4d40e08` is merged
  upstream, and Pillow's 13.1.0 milestone schedules a release for 2027-01-02;
  that planned date is not a published fix. Python 3.10 also resolves to
  affected Pillow 12.3.0.
  EvidenceGraph accepts text uploads and does not invoke Pillow's vulnerable
  ImageMath integer operators, but the optional UI dependency remains an
  unresolved scanner finding. No dependency pin or audit suppression was
  added. The application-level reachability assessment is not a substitute
  for an upstream patch.

The upload, deletion, and evidence-state details are documented in the
[repository security policy](../../SECURITY.md).

## Explicitly not ready

This is a trusted-local, single-user prototype. It has no authentication,
authorization, tenant isolation, rate limiting, encryption at rest, malware
scanning, or hardened network deployment. Do not expose it to untrusted
networks. Deletion is not forensic erasure: WAL/journal files, backups,
snapshots, copies, and caches outside the data directory may retain content.

No secrets were printed. `.env` patterns are ignored by Git, but no dedicated
scan of ignored local files was run; this report does not certify that local
ignored files, external copies, backups, or snapshots contain no credentials.

## Dependency scope

The final pip-audit covered the installed local environment (including the
semantic and UI extras and development tools), not a lockfile; the project has
no lockfile and dependencies are ranges. The UI extra was installed in the
local development environment for AppTest. A later fresh resolution can
change.
The installed versions after remediation included FastAPI 0.170.2, pip
26.3.1, filelock 4.7.0, opentelemetry-api 1.46.2, and transformers 5.27.1;
these versions are not locked in project metadata. CI audits a fresh
`dev,semantic` installation.
The chosen package license is also unresolved and requires maintainer
authorization. No source-document provenance or contributor rights manifest
was found to support a final MIT/Apache-2.0 recommendation.
