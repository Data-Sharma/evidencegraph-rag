# Security policy

## Supported versions

Only the current default branch is considered for security fixes. This project
is a local research prototype, not a hardened service.

## Reporting a vulnerability

Do not include credentials, private documents, or exploit details in a public
issue. Use GitHub's private vulnerability reporting for this repository if it
is enabled. If private reporting is unavailable, contact a repository
maintainer privately before disclosing details; a public issue is not a safe
place for sensitive reports.

## Deployment boundary

The API has no authentication, authorization, tenant isolation, rate limiting,
or malware scanning. Run it only in a trusted local environment; do not expose
it to untrusted networks. Deleting a document is application-level cleanup,
not forensic erasure of backups, snapshots, journals, or external copies.
