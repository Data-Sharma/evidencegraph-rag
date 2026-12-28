# Security Controls

Authentication is handled by the gateway using short-lived OIDC access tokens.
The API validates the issuer, audience, expiry, and tenant claim before opening
an application session. Authorization is enforced at the document-collection
boundary; a user may query only collections granted by the policy service.

Uploaded files are stored under opaque object keys rather than user-provided
filenames. The extraction worker rejects archives, limits decompressed size to
512 MiB, and scans content before it is indexed. Retrieved text is treated as
untrusted evidence and cannot authorize tool calls or change application
configuration.

Audit events record authentication failures, collection access decisions, and
document deletion. Secrets are supplied through the deployment secret manager,
not committed configuration files. Encryption in transit is mandatory, while
database encryption at rest is provided by the managed PostgreSQL service.
