# Human Relevance Review Package

## Instructions

This package contains all 38 questions from the two held-out sets. Review the question and exact source text before considering any retrieval ranking. For each item, complete only the blank `human_review` fields in the JSON template:

- `decision`: `agree`, `disagree`, or `uncertain`
- `rationale`: concise evidence-based reasoning

The existing agent audit is shown separately for context and is not a human decision. No human agreement is claimed. Do not modify the original questions, labels, or benchmark results.

## Package contents

- Questions: **38**
- Resolved corpus passages: **11**
- Original held-out questions: 19
- Hard-negative questions: 19
- Unanswerable questions: `h17`, `h18`, `hn17`, `hn18`
- Special distractor reviews: `hn08`, `hn13`

## Question review forms

### 1. `h01` (heldout)

**Question:** What must pass before a rolling deployment is considered ready?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 2. `h02` (heldout)

**Question:** How long may the ingestion worker wait between its final retry and the first retry?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 3. `h03` (heldout)

**Question:** Which events are retained in the security audit trail?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `f32a397d2e56e3c9:0` ? `security.md`

```text
# Security Controls Authentication is handled by the gateway using short-lived OIDC access tokens. The API validates the issuer, audience, expiry, and tenant claim before opening an application session. Authorization is enforced at the document-collection boundary; a user may query only collections granted by the policy service. Uploaded files are stored under opaque object keys rather than user-provided filenames. The extraction worker rejects archives, limits decompressed size to 512 MiB, and scans content before it is indexed. Retrieved text is treated as untrusted evidence and cannot authorize tool calls or change application configuration. Audit events record authentication failures, collection access decisions, and document deletion. Secrets are supplied through the deployment secret manager, not committed configuration files. Encryption in transit is mandatory, while database encryption at rest is provided by the managed PostgreSQL service.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 4. `h04` (heldout)

**Question:** Can text returned by search authorize an external tool call?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `f32a397d2e56e3c9:0` ? `security.md`

```text
# Security Controls Authentication is handled by the gateway using short-lived OIDC access tokens. The API validates the issuer, audience, expiry, and tenant claim before opening an application session. Authorization is enforced at the document-collection boundary; a user may query only collections granted by the policy service. Uploaded files are stored under opaque object keys rather than user-provided filenames. The extraction worker rejects archives, limits decompressed size to 512 MiB, and scans content before it is indexed. Retrieved text is treated as untrusted evidence and cannot authorize tool calls or change application configuration. Audit events record authentication failures, collection access decisions, and document deletion. Secrets are supplied through the deployment secret manager, not committed configuration files. Encryption in transit is mandatory, while database encryption at rest is provided by the managed PostgreSQL service.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 5. `h05` (heldout)

**Question:** Why are identifiers such as RAG-42 retained by lexical indexing?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `645f6f3d9d4f9326:0` ? `retrieval.md`

```text
# Retrieval Configuration The first-stage retriever uses a lexical index with lowercase tokenization and BM25 scoring. It removes no domain terms, because identifiers such as `RAG-42` and `TLS1.3` can be important evidence. The candidate limit is 24 passages per query before optional reranking. Semantic retrieval uses normalized 384-dimensional vectors generated by `all-MiniLM-L6-v2`. The semantic index is rebuilt offline after a model revision change; query serving does not generate document vectors. A result is eligible for citation only when its collection identifier matches the requested scope. The router sends comparison questions to both lexical and semantic candidates. For ordinary factual questions it starts with lexical retrieval and may add a semantic pass when evidence coverage is below the configured threshold. Ranking scores are signals for candidate selection, not proof that a claim is entailed.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 6. `h06` (heldout)

**Question:** When is the semantic document index rebuilt?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `645f6f3d9d4f9326:0` ? `retrieval.md`

```text
# Retrieval Configuration The first-stage retriever uses a lexical index with lowercase tokenization and BM25 scoring. It removes no domain terms, because identifiers such as `RAG-42` and `TLS1.3` can be important evidence. The candidate limit is 24 passages per query before optional reranking. Semantic retrieval uses normalized 384-dimensional vectors generated by `all-MiniLM-L6-v2`. The semantic index is rebuilt offline after a model revision change; query serving does not generate document vectors. A result is eligible for citation only when its collection identifier matches the requested scope. The router sends comparison questions to both lexical and semantic candidates. For ordinary factual questions it starts with lexical retrieval and may add a semantic pass when evidence coverage is below the configured threshold. Ranking scores are signals for candidate selection, not proof that a claim is entailed.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 7. `h07` (heldout)

**Question:** What two operational measurements determine the query latency alert?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `5fbecd84262c2241:0` ? `operations.md`

```text
# Operations and Recovery Backups run every six hours and retain daily snapshots for 30 days. Recovery testing restores a database snapshot into an isolated account and verifies that document counts, collection grants, and audit records are present. The recovery objective is a maximum data loss of six hours and a service restoration target of two hours. The ingestion queue exposes backlog depth, oldest pending age, and dead-letter count. An operator may pause consumers during an incident, but new uploads remain accepted and are marked pending. The runbook requires an incident identifier for manual replay and records the operator, timestamp, and reason. Latency alerts use a rolling five-minute window. An alert fires when the 95th percentile query latency exceeds 1.5 seconds for two consecutive windows. This threshold is separate from the recovery objectives and does not change retrieval ranking.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 8. `h08` (heldout)

**Question:** What are the data-loss and restoration targets for recovery?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `5fbecd84262c2241:0` ? `operations.md`

```text
# Operations and Recovery Backups run every six hours and retain daily snapshots for 30 days. Recovery testing restores a database snapshot into an isolated account and verifies that document counts, collection grants, and audit records are present. The recovery objective is a maximum data loss of six hours and a service restoration target of two hours. The ingestion queue exposes backlog depth, oldest pending age, and dead-letter count. An operator may pause consumers during an incident, but new uploads remain accepted and are marked pending. The runbook requires an incident identifier for manual replay and records the operator, timestamp, and reason. Latency alerts use a rolling five-minute window. An alert fires when the 95th percentile query latency exceeds 1.5 seconds for two consecutive windows. This threshold is separate from the recovery objectives and does not change retrieval ranking.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 9. `h09` (heldout)

**Question:** What remains after a document's content is deleted?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `c546a7afcea3491a:0` ? `data-model.md`

```text
# Data Model Each document belongs to exactly one collection and has an immutable ingestion identifier. Replacing a source file creates a new document version while preserving the prior version for audit lookup. A passage stores its document version, character offsets, and zero-based chunk position. Collection grants are represented separately from documents so that revoking a grant does not rewrite provenance. Deletion is a two-phase operation: the document is first marked pending deletion, then the worker removes source objects, passages, and derived embeddings. Audit records remain after content deletion. The query record stores the normalized question, selected collection IDs, and retrieval diagnostics. It does not store a generated answer as evidence; answer citation records refer back to passage IDs and document versions.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 10. `h10` (heldout)

**Question:** How does replacing a source file affect provenance?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `c546a7afcea3491a:0` ? `data-model.md`

```text
# Data Model Each document belongs to exactly one collection and has an immutable ingestion identifier. Replacing a source file creates a new document version while preserving the prior version for audit lookup. A passage stores its document version, character offsets, and zero-based chunk position. Collection grants are represented separately from documents so that revoking a grant does not rewrite provenance. Deletion is a two-phase operation: the document is first marked pending deletion, then the worker removes source objects, passages, and derived embeddings. Audit records remain after content deletion. The query record stores the normalized question, selected collection IDs, and retrieval diagnostics. It does not store a generated answer as evidence; answer citation records refer back to passage IDs and document versions.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 11. `h11` (heldout)

**Question:** Which values identify a passage's location within its source?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `c546a7afcea3491a:0` ? `data-model.md`

```text
# Data Model Each document belongs to exactly one collection and has an immutable ingestion identifier. Replacing a source file creates a new document version while preserving the prior version for audit lookup. A passage stores its document version, character offsets, and zero-based chunk position. Collection grants are represented separately from documents so that revoking a grant does not rewrite provenance. Deletion is a two-phase operation: the document is first marked pending deletion, then the worker removes source objects, passages, and derived embeddings. Audit records remain after content deletion. The query record stores the normalized question, selected collection IDs, and retrieval diagnostics. It does not store a generated answer as evidence; answer citation records refer back to passage IDs and document versions.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 12. `h12` (heldout)

**Question:** What does the fake encoder test prove about repeated indexing?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `9dc17bb07b764bdb:0` ? `testing.md`

```text
# Testing Policy Unit tests cover tokenization, identifier validation, cache invalidation, and metric calculations without network access. Integration tests use a temporary database and a fake embedding encoder with predictable vectors. They verify that a repeated indexing run performs no unnecessary document encoding. Release tests load a fixed corpus and question file from version control. Every answerable question has passage-level relevance labels reviewed by a researcher; unanswerable questions have an empty label set. Benchmark results are stored as new artifacts rather than replacing earlier runs. Load tests use synthetic traffic and are not retrieval-quality evaluations. They measure throughput and tail latency only. A passing load test cannot establish that a retrieved passage supports the question.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 13. `h13` (heldout)

**Question:** Which benchmark cases have manually reviewed passage labels?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `9dc17bb07b764bdb:0` ? `testing.md`

```text
# Testing Policy Unit tests cover tokenization, identifier validation, cache invalidation, and metric calculations without network access. Integration tests use a temporary database and a fake embedding encoder with predictable vectors. They verify that a repeated indexing run performs no unnecessary document encoding. Release tests load a fixed corpus and question file from version control. Every answerable question has passage-level relevance labels reviewed by a researcher; unanswerable questions have an empty label set. Benchmark results are stored as new artifacts rather than replacing earlier runs. Load tests use synthetic traffic and are not retrieval-quality evaluations. They measure throughput and tail latency only. A passing load test cannot establish that a retrieved passage supports the question.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 14. `h14` (heldout)

**Question:** What happens to new uploads if queue consumers are paused?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `5fbecd84262c2241:0` ? `operations.md`

```text
# Operations and Recovery Backups run every six hours and retain daily snapshots for 30 days. Recovery testing restores a database snapshot into an isolated account and verifies that document counts, collection grants, and audit records are present. The recovery objective is a maximum data loss of six hours and a service restoration target of two hours. The ingestion queue exposes backlog depth, oldest pending age, and dead-letter count. An operator may pause consumers during an incident, but new uploads remain accepted and are marked pending. The runbook requires an incident identifier for manual replay and records the operator, timestamp, and reason. Latency alerts use a rolling five-minute window. An alert fires when the 95th percentile query latency exceeds 1.5 seconds for two consecutive windows. This threshold is separate from the recovery objectives and does not change retrieval ranking.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 15. `h15` (heldout)

**Question:** Which database engine is used for production metadata?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 16. `h16` (heldout)

**Question:** What storage systems hold metadata and original uploaded files?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 17. `h19` (heldout)

**Question:** Which safeguards cover both stored uploads and their access?

**Answerability label:** `true`
**Question type:** `unspecified`

**Labeled passage(s):**

#### `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

#### `f32a397d2e56e3c9:0` ? `security.md`

```text
# Security Controls Authentication is handled by the gateway using short-lived OIDC access tokens. The API validates the issuer, audience, expiry, and tenant claim before opening an application session. Authorization is enforced at the document-collection boundary; a user may query only collections granted by the policy service. Uploaded files are stored under opaque object keys rather than user-provided filenames. The extraction worker rejects archives, limits decompressed size to 512 MiB, and scans content before it is indexed. Retrieved text is treated as untrusted evidence and cannot authorize tool calls or change application configuration. Audit events record authentication failures, collection access decisions, and document deletion. Secrets are supplied through the deployment secret manager, not committed configuration files. Encryption in transit is mandatory, while database encryption at rest is provided by the managed PostgreSQL service.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 18. `h17` (heldout)

**Question:** Which cloud vendor supplies the object store?

**Answerability label:** `false`
**Question type:** `unspecified`

**Unanswerable review context:** The question has no labeled passage. Inspect the complete corpus context below for whether the requested fact is stated anywhere.

#### `c546a7afcea3491a:0` ? `data-model.md`

```text
# Data Model Each document belongs to exactly one collection and has an immutable ingestion identifier. Replacing a source file creates a new document version while preserving the prior version for audit lookup. A passage stores its document version, character offsets, and zero-based chunk position. Collection grants are represented separately from documents so that revoking a grant does not rewrite provenance. Deletion is a two-phase operation: the document is first marked pending deletion, then the worker removes source objects, passages, and derived embeddings. Audit records remain after content deletion. The query record stores the normalized question, selected collection IDs, and retrieval diagnostics. It does not store a generated answer as evidence; answer citation records refer back to passage IDs and document versions.
```

#### `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

#### `5fbecd84262c2241:0` ? `operations.md`

```text
# Operations and Recovery Backups run every six hours and retain daily snapshots for 30 days. Recovery testing restores a database snapshot into an isolated account and verifies that document counts, collection grants, and audit records are present. The recovery objective is a maximum data loss of six hours and a service restoration target of two hours. The ingestion queue exposes backlog depth, oldest pending age, and dead-letter count. An operator may pause consumers during an incident, but new uploads remain accepted and are marked pending. The runbook requires an incident identifier for manual replay and records the operator, timestamp, and reason. Latency alerts use a rolling five-minute window. An alert fires when the 95th percentile query latency exceeds 1.5 seconds for two consecutive windows. This threshold is separate from the recovery objectives and does not change retrieval ranking.
```

#### `645f6f3d9d4f9326:0` ? `retrieval.md`

```text
# Retrieval Configuration The first-stage retriever uses a lexical index with lowercase tokenization and BM25 scoring. It removes no domain terms, because identifiers such as `RAG-42` and `TLS1.3` can be important evidence. The candidate limit is 24 passages per query before optional reranking. Semantic retrieval uses normalized 384-dimensional vectors generated by `all-MiniLM-L6-v2`. The semantic index is rebuilt offline after a model revision change; query serving does not generate document vectors. A result is eligible for citation only when its collection identifier matches the requested scope. The router sends comparison questions to both lexical and semantic candidates. For ordinary factual questions it starts with lexical retrieval and may add a semantic pass when evidence coverage is below the configured threshold. Ranking scores are signals for candidate selection, not proof that a claim is entailed.
```

#### `f32a397d2e56e3c9:0` ? `security.md`

```text
# Security Controls Authentication is handled by the gateway using short-lived OIDC access tokens. The API validates the issuer, audience, expiry, and tenant claim before opening an application session. Authorization is enforced at the document-collection boundary; a user may query only collections granted by the policy service. Uploaded files are stored under opaque object keys rather than user-provided filenames. The extraction worker rejects archives, limits decompressed size to 512 MiB, and scans content before it is indexed. Retrieved text is treated as untrusted evidence and cannot authorize tool calls or change application configuration. Audit events record authentication failures, collection access decisions, and document deletion. Secrets are supplied through the deployment secret manager, not committed configuration files. Encryption in transit is mandatory, while database encryption at rest is provided by the managed PostgreSQL service.
```

#### `9dc17bb07b764bdb:0` ? `testing.md`

```text
# Testing Policy Unit tests cover tokenization, identifier validation, cache invalidation, and metric calculations without network access. Integration tests use a temporary database and a fake embedding encoder with predictable vectors. They verify that a repeated indexing run performs no unnecessary document encoding. Release tests load a fixed corpus and question file from version control. Every answerable question has passage-level relevance labels reviewed by a researcher; unanswerable questions have an empty label set. Benchmark results are stored as new artifacts rather than replacing earlier runs. Load tests use synthetic traffic and are not retrieval-quality evaluations. They measure throughput and tail latency only. A passing load test cannot establish that a retrieved passage supports the question.
```

#### `cbee4407be28431d:0` ? `api_limits.md`

```text
# API Limits and Timeouts The public query endpoint accepts at most 32 retrieved candidates and rejects a request when the serialized question exceeds 8 KiB. A single query may run for up to 45 seconds; the gateway returns HTTP 504 when that deadline expires. These limits apply to query serving and are independent of document ingestion. The upload endpoint accepts files up to 100 MiB and uses a separate 10-minute client timeout. Upload size and query candidate limits are intentionally different because extraction and retrieval have different resource profiles. When the candidate limit is reached, the retriever truncates the ranked candidate list before evidence formatting. It does not imply that the omitted passages were irrelevant; it is a serving budget.
```

#### `9105ac7959ecba90:0` ? `observability.md`

```text
# Observability and SLOs Query telemetry records request count, retrieval duration, evidence coverage, and response state. It deliberately omits question text and passage contents from ordinary metrics labels to avoid high-cardinality sensitive data. The query service objective is 99.5 percent successful responses per calendar month. A retrieval latency alert fires when p95 exceeds 1.5 seconds for two consecutive five-minute windows. A separate worker alert fires when the oldest pending job is more than 20 minutes old. These service indicators describe reliability and latency, not whether a retrieved passage is actually relevant. Relevance is measured by the offline retrieval benchmark.
```

#### `e48a188d931aeaf0:0` ? `retrieval_safety.md`

```text
# Retrieval Safety Boundaries The candidate budget is enforced before evidence formatting, while collection authorization is enforced before candidate retrieval. A passage from another collection is not eligible for citation even if its text has a high similarity score. The semantic index stores normalized vectors and model metadata. A cache entry with a different passage hash or model revision is ignored and recomputed offline. Query vectors are never written into the document embedding cache. A relevance score is not a confidence score for an answer. The answer layer must preserve passage identifiers and may abstain when evidence coverage is insufficient. Retrieval safety checks do not change lexical or semantic ranking.
```

#### `0dc907ce3879e3c1:0` ? `schema_migrations.md`

```text
# Schema Migration Procedure A release acquires a PostgreSQL advisory lock before applying migrations. The migration command waits at most 30 seconds for that lock and exits without changing the schema if the lock is unavailable. A release is blocked until the migration command exits successfully. Migrations are forward-only in production. Destructive column removal requires one release that stops writing the column and a later release that removes it. Rollback means returning the application code to the previous revision; it does not automatically reverse an already applied migration. The migration lock and the worker readiness check are separate gates. Passing one does not establish that the other has passed.
```

#### `767c7a4e289a22e5:0` ? `worker_failures.md`

```text
# Worker Failure Handling The extraction worker marks a job `blocked` after the fourth failed attempt. Malformed UTF-8 and archive-bomb detection are terminal failure categories; transient object-store timeouts are retried. A blocked job is visible to operators and is not silently requeued. Embedding preparation is a separate worker phase. If the configured model revision is unavailable, the phase records `model_unavailable` and leaves the document indexed lexically. This fallback preserves lexical search but does not claim that semantic vectors exist. The worker owns retry state and dead-letter placement. The API only reports the current document status and does not perform extraction retries.
```

**Agent audit (not a human decision):**
- Review decision: `potentially_unanswerable_supported`
- Notes: The corpus names an object store or managed PostgreSQL but does not name a cloud vendor.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 19. `h18` (heldout)

**Question:** What is the exact percentage reduction in retrieval cost after semantic indexing?

**Answerability label:** `false`
**Question type:** `unspecified`

**Unanswerable review context:** The question has no labeled passage. Inspect the complete corpus context below for whether the requested fact is stated anywhere.

#### `c546a7afcea3491a:0` ? `data-model.md`

```text
# Data Model Each document belongs to exactly one collection and has an immutable ingestion identifier. Replacing a source file creates a new document version while preserving the prior version for audit lookup. A passage stores its document version, character offsets, and zero-based chunk position. Collection grants are represented separately from documents so that revoking a grant does not rewrite provenance. Deletion is a two-phase operation: the document is first marked pending deletion, then the worker removes source objects, passages, and derived embeddings. Audit records remain after content deletion. The query record stores the normalized question, selected collection IDs, and retrieval diagnostics. It does not store a generated answer as evidence; answer citation records refer back to passage IDs and document versions.
```

#### `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

#### `5fbecd84262c2241:0` ? `operations.md`

```text
# Operations and Recovery Backups run every six hours and retain daily snapshots for 30 days. Recovery testing restores a database snapshot into an isolated account and verifies that document counts, collection grants, and audit records are present. The recovery objective is a maximum data loss of six hours and a service restoration target of two hours. The ingestion queue exposes backlog depth, oldest pending age, and dead-letter count. An operator may pause consumers during an incident, but new uploads remain accepted and are marked pending. The runbook requires an incident identifier for manual replay and records the operator, timestamp, and reason. Latency alerts use a rolling five-minute window. An alert fires when the 95th percentile query latency exceeds 1.5 seconds for two consecutive windows. This threshold is separate from the recovery objectives and does not change retrieval ranking.
```

#### `645f6f3d9d4f9326:0` ? `retrieval.md`

```text
# Retrieval Configuration The first-stage retriever uses a lexical index with lowercase tokenization and BM25 scoring. It removes no domain terms, because identifiers such as `RAG-42` and `TLS1.3` can be important evidence. The candidate limit is 24 passages per query before optional reranking. Semantic retrieval uses normalized 384-dimensional vectors generated by `all-MiniLM-L6-v2`. The semantic index is rebuilt offline after a model revision change; query serving does not generate document vectors. A result is eligible for citation only when its collection identifier matches the requested scope. The router sends comparison questions to both lexical and semantic candidates. For ordinary factual questions it starts with lexical retrieval and may add a semantic pass when evidence coverage is below the configured threshold. Ranking scores are signals for candidate selection, not proof that a claim is entailed.
```

#### `f32a397d2e56e3c9:0` ? `security.md`

```text
# Security Controls Authentication is handled by the gateway using short-lived OIDC access tokens. The API validates the issuer, audience, expiry, and tenant claim before opening an application session. Authorization is enforced at the document-collection boundary; a user may query only collections granted by the policy service. Uploaded files are stored under opaque object keys rather than user-provided filenames. The extraction worker rejects archives, limits decompressed size to 512 MiB, and scans content before it is indexed. Retrieved text is treated as untrusted evidence and cannot authorize tool calls or change application configuration. Audit events record authentication failures, collection access decisions, and document deletion. Secrets are supplied through the deployment secret manager, not committed configuration files. Encryption in transit is mandatory, while database encryption at rest is provided by the managed PostgreSQL service.
```

#### `9dc17bb07b764bdb:0` ? `testing.md`

```text
# Testing Policy Unit tests cover tokenization, identifier validation, cache invalidation, and metric calculations without network access. Integration tests use a temporary database and a fake embedding encoder with predictable vectors. They verify that a repeated indexing run performs no unnecessary document encoding. Release tests load a fixed corpus and question file from version control. Every answerable question has passage-level relevance labels reviewed by a researcher; unanswerable questions have an empty label set. Benchmark results are stored as new artifacts rather than replacing earlier runs. Load tests use synthetic traffic and are not retrieval-quality evaluations. They measure throughput and tail latency only. A passing load test cannot establish that a retrieved passage supports the question.
```

#### `cbee4407be28431d:0` ? `api_limits.md`

```text
# API Limits and Timeouts The public query endpoint accepts at most 32 retrieved candidates and rejects a request when the serialized question exceeds 8 KiB. A single query may run for up to 45 seconds; the gateway returns HTTP 504 when that deadline expires. These limits apply to query serving and are independent of document ingestion. The upload endpoint accepts files up to 100 MiB and uses a separate 10-minute client timeout. Upload size and query candidate limits are intentionally different because extraction and retrieval have different resource profiles. When the candidate limit is reached, the retriever truncates the ranked candidate list before evidence formatting. It does not imply that the omitted passages were irrelevant; it is a serving budget.
```

#### `9105ac7959ecba90:0` ? `observability.md`

```text
# Observability and SLOs Query telemetry records request count, retrieval duration, evidence coverage, and response state. It deliberately omits question text and passage contents from ordinary metrics labels to avoid high-cardinality sensitive data. The query service objective is 99.5 percent successful responses per calendar month. A retrieval latency alert fires when p95 exceeds 1.5 seconds for two consecutive five-minute windows. A separate worker alert fires when the oldest pending job is more than 20 minutes old. These service indicators describe reliability and latency, not whether a retrieved passage is actually relevant. Relevance is measured by the offline retrieval benchmark.
```

#### `e48a188d931aeaf0:0` ? `retrieval_safety.md`

```text
# Retrieval Safety Boundaries The candidate budget is enforced before evidence formatting, while collection authorization is enforced before candidate retrieval. A passage from another collection is not eligible for citation even if its text has a high similarity score. The semantic index stores normalized vectors and model metadata. A cache entry with a different passage hash or model revision is ignored and recomputed offline. Query vectors are never written into the document embedding cache. A relevance score is not a confidence score for an answer. The answer layer must preserve passage identifiers and may abstain when evidence coverage is insufficient. Retrieval safety checks do not change lexical or semantic ranking.
```

#### `0dc907ce3879e3c1:0` ? `schema_migrations.md`

```text
# Schema Migration Procedure A release acquires a PostgreSQL advisory lock before applying migrations. The migration command waits at most 30 seconds for that lock and exits without changing the schema if the lock is unavailable. A release is blocked until the migration command exits successfully. Migrations are forward-only in production. Destructive column removal requires one release that stops writing the column and a later release that removes it. Rollback means returning the application code to the previous revision; it does not automatically reverse an already applied migration. The migration lock and the worker readiness check are separate gates. Passing one does not establish that the other has passed.
```

#### `767c7a4e289a22e5:0` ? `worker_failures.md`

```text
# Worker Failure Handling The extraction worker marks a job `blocked` after the fourth failed attempt. Malformed UTF-8 and archive-bomb detection are terminal failure categories; transient object-store timeouts are retried. A blocked job is visible to operators and is not silently requeued. Embedding preparation is a separate worker phase. If the configured model revision is unavailable, the phase records `model_unavailable` and leaves the document indexed lexically. This fallback preserves lexical search but does not claim that semantic vectors exist. The worker owns retry state and dead-letter placement. The API only reports the current document status and does not perform extraction retries.
```

**Agent audit (not a human decision):**
- Review decision: `potentially_unanswerable_supported`
- Notes: The corpus contains no stated percentage guaranteeing semantic-candidate relevance or retrieval-cost reduction.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 20. `hn01` (heldout_hard_negatives)

**Question:** What is the maximum number of candidates retained before evidence formatting?

**Answerability label:** `true`
**Question type:** `exact_configuration`

**Labeled passage(s):**

#### `cbee4407be28431d:0` ? `api_limits.md`

```text
# API Limits and Timeouts The public query endpoint accepts at most 32 retrieved candidates and rejects a request when the serialized question exceeds 8 KiB. A single query may run for up to 45 seconds; the gateway returns HTTP 504 when that deadline expires. These limits apply to query serving and are independent of document ingestion. The upload endpoint accepts files up to 100 MiB and uses a separate 10-minute client timeout. Upload size and query candidate limits are intentionally different because extraction and retrieval have different resource profiles. When the candidate limit is reached, the retriever truncates the ranked candidate list before evidence formatting. It does not imply that the omitted passages were irrelevant; it is a serving budget.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 21. `hn02` (heldout_hard_negatives)

**Question:** Which deadline causes the gateway to return HTTP 504 for a query?

**Answerability label:** `true`
**Question type:** `exact_configuration`

**Labeled passage(s):**

#### `cbee4407be28431d:0` ? `api_limits.md`

```text
# API Limits and Timeouts The public query endpoint accepts at most 32 retrieved candidates and rejects a request when the serialized question exceeds 8 KiB. A single query may run for up to 45 seconds; the gateway returns HTTP 504 when that deadline expires. These limits apply to query serving and are independent of document ingestion. The upload endpoint accepts files up to 100 MiB and uses a separate 10-minute client timeout. Upload size and query candidate limits are intentionally different because extraction and retrieval have different resource profiles. When the candidate limit is reached, the retriever truncates the ranked candidate list before evidence formatting. It does not imply that the omitted passages were irrelevant; it is a serving budget.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 22. `hn03` (heldout_hard_negatives)

**Question:** What happens after an extraction job has failed four times?

**Answerability label:** `true`
**Question type:** `failure_condition`

**Labeled passage(s):**

#### `767c7a4e289a22e5:0` ? `worker_failures.md`

```text
# Worker Failure Handling The extraction worker marks a job `blocked` after the fourth failed attempt. Malformed UTF-8 and archive-bomb detection are terminal failure categories; transient object-store timeouts are retried. A blocked job is visible to operators and is not silently requeued. Embedding preparation is a separate worker phase. If the configured model revision is unavailable, the phase records `model_unavailable` and leaves the document indexed lexically. This fallback preserves lexical search but does not claim that semantic vectors exist. The worker owns retry state and dead-letter placement. The API only reports the current document status and does not perform extraction retries.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 23. `hn04` (heldout_hard_negatives)

**Question:** Which object-store failure is retried rather than treated as terminal?

**Answerability label:** `true`
**Question type:** `failure_condition`

**Labeled passage(s):**

#### `767c7a4e289a22e5:0` ? `worker_failures.md`

```text
# Worker Failure Handling The extraction worker marks a job `blocked` after the fourth failed attempt. Malformed UTF-8 and archive-bomb detection are terminal failure categories; transient object-store timeouts are retried. A blocked job is visible to operators and is not silently requeued. Embedding preparation is a separate worker phase. If the configured model revision is unavailable, the phase records `model_unavailable` and leaves the document indexed lexically. This fallback preserves lexical search but does not claim that semantic vectors exist. The worker owns retry state and dead-letter placement. The API only reports the current document status and does not perform extraction retries.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 24. `hn05` (heldout_hard_negatives)

**Question:** Who owns retry state and dead-letter placement?

**Answerability label:** `true`
**Question type:** `component_responsibility`

**Labeled passage(s):**

#### `767c7a4e289a22e5:0` ? `worker_failures.md`

```text
# Worker Failure Handling The extraction worker marks a job `blocked` after the fourth failed attempt. Malformed UTF-8 and archive-bomb detection are terminal failure categories; transient object-store timeouts are retried. A blocked job is visible to operators and is not silently requeued. Embedding preparation is a separate worker phase. If the configured model revision is unavailable, the phase records `model_unavailable` and leaves the document indexed lexically. This fallback preserves lexical search but does not claim that semantic vectors exist. The worker owns retry state and dead-letter placement. The API only reports the current document status and does not perform extraction retries.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 25. `hn06` (heldout_hard_negatives)

**Question:** What information is deliberately excluded from ordinary query metric labels?

**Answerability label:** `true`
**Question type:** `privacy_detail`

**Labeled passage(s):**

#### `9105ac7959ecba90:0` ? `observability.md`

```text
# Observability and SLOs Query telemetry records request count, retrieval duration, evidence coverage, and response state. It deliberately omits question text and passage contents from ordinary metrics labels to avoid high-cardinality sensitive data. The query service objective is 99.5 percent successful responses per calendar month. A retrieval latency alert fires when p95 exceeds 1.5 seconds for two consecutive five-minute windows. A separate worker alert fires when the oldest pending job is more than 20 minutes old. These service indicators describe reliability and latency, not whether a retrieved passage is actually relevant. Relevance is measured by the offline retrieval benchmark.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 26. `hn07` (heldout_hard_negatives)

**Question:** What monthly successful-response objective applies to the query service?

**Answerability label:** `true`
**Question type:** `exact_slo`

**Labeled passage(s):**

#### `9105ac7959ecba90:0` ? `observability.md`

```text
# Observability and SLOs Query telemetry records request count, retrieval duration, evidence coverage, and response state. It deliberately omits question text and passage contents from ordinary metrics labels to avoid high-cardinality sensitive data. The query service objective is 99.5 percent successful responses per calendar month. A retrieval latency alert fires when p95 exceeds 1.5 seconds for two consecutive five-minute windows. A separate worker alert fires when the oldest pending job is more than 20 minutes old. These service indicators describe reliability and latency, not whether a retrieved passage is actually relevant. Relevance is measured by the offline retrieval benchmark.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 27. `hn08` (heldout_hard_negatives)

**Question:** When does the oldest-pending-job alert fire?

**Answerability label:** `true`
**Question type:** `exact_threshold`

**Labeled passage(s):**

#### `9105ac7959ecba90:0` ? `observability.md`

```text
# Observability and SLOs Query telemetry records request count, retrieval duration, evidence coverage, and response state. It deliberately omits question text and passage contents from ordinary metrics labels to avoid high-cardinality sensitive data. The query service objective is 99.5 percent successful responses per calendar month. A retrieval latency alert fires when p95 exceeds 1.5 seconds for two consecutive five-minute windows. A separate worker alert fires when the oldest pending job is more than 20 minutes old. These service indicators describe reliability and latency, not whether a retrieved passage is actually relevant. Relevance is measured by the offline retrieval benchmark.
```

**Top semantic distractors for separate ranking review:**

- Rank 1, score `0.401629`, `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

- Rank 3, score `0.376651`, `5fbecd84262c2241:0` ? `operations.md`

```text
# Operations and Recovery Backups run every six hours and retain daily snapshots for 30 days. Recovery testing restores a database snapshot into an isolated account and verifies that document counts, collection grants, and audit records are present. The recovery objective is a maximum data loss of six hours and a service restoration target of two hours. The ingestion queue exposes backlog depth, oldest pending age, and dead-letter count. An operator may pause consumers during an incident, but new uploads remain accepted and are marked pending. The runbook requires an incident identifier for manual replay and records the operator, timestamp, and reason. Latency alerts use a rolling five-minute window. An alert fires when the 95th percentile query latency exceeds 1.5 seconds for two consecutive windows. This threshold is separate from the recovery objectives and does not change retrieval ranking.
```

- Rank 4, score `0.307854`, `767c7a4e289a22e5:0` ? `worker_failures.md`

```text
# Worker Failure Handling The extraction worker marks a job `blocked` after the fourth failed attempt. Malformed UTF-8 and archive-bomb detection are terminal failure categories; transient object-store timeouts are retried. A blocked job is visible to operators and is not silently requeued. Embedding preparation is a separate worker phase. If the configured model revision is unavailable, the phase records `model_unavailable` and leaves the document indexed lexically. This fallback preserves lexical search but does not claim that semantic vectors exist. The worker owns retry state and dead-letter placement. The API only reports the current document status and does not perform extraction retries.
```

- Rank 5, score `0.156510`, `0dc907ce3879e3c1:0` ? `schema_migrations.md`

```text
# Schema Migration Procedure A release acquires a PostgreSQL advisory lock before applying migrations. The migration command waits at most 30 seconds for that lock and exits without changing the schema if the lock is unavailable. A release is blocked until the migration command exits successfully. Migrations are forward-only in production. Destructive column removal requires one release that stops writing the column and a later release that removes it. Rollback means returning the application code to the previous revision; it does not automatically reverse an already applied migration. The migration lock and the worker readiness check are separate gates. Passing one does not establish that the other has passed.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 28. `hn09` (heldout_hard_negatives)

**Question:** How long does a migration command wait for the PostgreSQL advisory lock?

**Answerability label:** `true`
**Question type:** `exact_configuration`

**Labeled passage(s):**

#### `0dc907ce3879e3c1:0` ? `schema_migrations.md`

```text
# Schema Migration Procedure A release acquires a PostgreSQL advisory lock before applying migrations. The migration command waits at most 30 seconds for that lock and exits without changing the schema if the lock is unavailable. A release is blocked until the migration command exits successfully. Migrations are forward-only in production. Destructive column removal requires one release that stops writing the column and a later release that removes it. Rollback means returning the application code to the previous revision; it does not automatically reverse an already applied migration. The migration lock and the worker readiness check are separate gates. Passing one does not establish that the other has passed.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 29. `hn10` (heldout_hard_negatives)

**Question:** What does rollback do after a production migration has already been applied?

**Answerability label:** `true`
**Question type:** `operational_semantics`

**Labeled passage(s):**

#### `0dc907ce3879e3c1:0` ? `schema_migrations.md`

```text
# Schema Migration Procedure A release acquires a PostgreSQL advisory lock before applying migrations. The migration command waits at most 30 seconds for that lock and exits without changing the schema if the lock is unavailable. A release is blocked until the migration command exits successfully. Migrations are forward-only in production. Destructive column removal requires one release that stops writing the column and a later release that removes it. Rollback means returning the application code to the previous revision; it does not automatically reverse an already applied migration. The migration lock and the worker readiness check are separate gates. Passing one does not establish that the other has passed.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 30. `hn11` (heldout_hard_negatives)

**Question:** Which two gates must both pass before a release proceeds?

**Answerability label:** `true`
**Question type:** `multi_document_evidence`

**Labeled passage(s):**

#### `0dc907ce3879e3c1:0` ? `schema_migrations.md`

```text
# Schema Migration Procedure A release acquires a PostgreSQL advisory lock before applying migrations. The migration command waits at most 30 seconds for that lock and exits without changing the schema if the lock is unavailable. A release is blocked until the migration command exits successfully. Migrations are forward-only in production. Destructive column removal requires one release that stops writing the column and a later release that removes it. Rollback means returning the application code to the previous revision; it does not automatically reverse an already applied migration. The migration lock and the worker readiness check are separate gates. Passing one does not establish that the other has passed.
```

#### `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 31. `hn12` (heldout_hard_negatives)

**Question:** What prevents a passage from another collection being cited despite a high similarity score?

**Answerability label:** `true`
**Question type:** `safety_boundary`

**Labeled passage(s):**

#### `e48a188d931aeaf0:0` ? `retrieval_safety.md`

```text
# Retrieval Safety Boundaries The candidate budget is enforced before evidence formatting, while collection authorization is enforced before candidate retrieval. A passage from another collection is not eligible for citation even if its text has a high similarity score. The semantic index stores normalized vectors and model metadata. A cache entry with a different passage hash or model revision is ignored and recomputed offline. Query vectors are never written into the document embedding cache. A relevance score is not a confidence score for an answer. The answer layer must preserve passage identifiers and may abstain when evidence coverage is insufficient. Retrieval safety checks do not change lexical or semantic ranking.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 32. `hn13` (heldout_hard_negatives)

**Question:** Which cache changes force a document vector to be recomputed?

**Answerability label:** `true`
**Question type:** `cache_invalidation`

**Labeled passage(s):**

#### `e48a188d931aeaf0:0` ? `retrieval_safety.md`

```text
# Retrieval Safety Boundaries The candidate budget is enforced before evidence formatting, while collection authorization is enforced before candidate retrieval. A passage from another collection is not eligible for citation even if its text has a high similarity score. The semantic index stores normalized vectors and model metadata. A cache entry with a different passage hash or model revision is ignored and recomputed offline. Query vectors are never written into the document embedding cache. A relevance score is not a confidence score for an answer. The answer layer must preserve passage identifiers and may abstain when evidence coverage is insufficient. Retrieval safety checks do not change lexical or semantic ranking.
```

**Top semantic distractors for separate ranking review:**

- Rank 1, score `0.344074`, `767c7a4e289a22e5:0` ? `worker_failures.md`

```text
# Worker Failure Handling The extraction worker marks a job `blocked` after the fourth failed attempt. Malformed UTF-8 and archive-bomb detection are terminal failure categories; transient object-store timeouts are retried. A blocked job is visible to operators and is not silently requeued. Embedding preparation is a separate worker phase. If the configured model revision is unavailable, the phase records `model_unavailable` and leaves the document indexed lexically. This fallback preserves lexical search but does not claim that semantic vectors exist. The worker owns retry state and dead-letter placement. The API only reports the current document status and does not perform extraction retries.
```

- Rank 2, score `0.340930`, `c546a7afcea3491a:0` ? `data-model.md`

```text
# Data Model Each document belongs to exactly one collection and has an immutable ingestion identifier. Replacing a source file creates a new document version while preserving the prior version for audit lookup. A passage stores its document version, character offsets, and zero-based chunk position. Collection grants are represented separately from documents so that revoking a grant does not rewrite provenance. Deletion is a two-phase operation: the document is first marked pending deletion, then the worker removes source objects, passages, and derived embeddings. Audit records remain after content deletion. The query record stores the normalized question, selected collection IDs, and retrieval diagnostics. It does not store a generated answer as evidence; answer citation records refer back to passage IDs and document versions.
```

- Rank 4, score `0.189363`, `645f6f3d9d4f9326:0` ? `retrieval.md`

```text
# Retrieval Configuration The first-stage retriever uses a lexical index with lowercase tokenization and BM25 scoring. It removes no domain terms, because identifiers such as `RAG-42` and `TLS1.3` can be important evidence. The candidate limit is 24 passages per query before optional reranking. Semantic retrieval uses normalized 384-dimensional vectors generated by `all-MiniLM-L6-v2`. The semantic index is rebuilt offline after a model revision change; query serving does not generate document vectors. A result is eligible for citation only when its collection identifier matches the requested scope. The router sends comparison questions to both lexical and semantic candidates. For ordinary factual questions it starts with lexical retrieval and may add a semantic pass when evidence coverage is below the configured threshold. Ranking scores are signals for candidate selection, not proof that a claim is entailed.
```

- Rank 5, score `0.188636`, `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 33. `hn14` (heldout_hard_negatives)

**Question:** Are query vectors stored in the document embedding cache?

**Answerability label:** `true`
**Question type:** `boundary_fact`

**Labeled passage(s):**

#### `e48a188d931aeaf0:0` ? `retrieval_safety.md`

```text
# Retrieval Safety Boundaries The candidate budget is enforced before evidence formatting, while collection authorization is enforced before candidate retrieval. A passage from another collection is not eligible for citation even if its text has a high similarity score. The semantic index stores normalized vectors and model metadata. A cache entry with a different passage hash or model revision is ignored and recomputed offline. Query vectors are never written into the document embedding cache. A relevance score is not a confidence score for an answer. The answer layer must preserve passage identifiers and may abstain when evidence coverage is insufficient. Retrieval safety checks do not change lexical or semantic ranking.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 34. `hn15` (heldout_hard_negatives)

**Question:** What exact query latency threshold and window trigger the retrieval alert?

**Answerability label:** `true`
**Question type:** `cross_document_distractor`

**Labeled passage(s):**

#### `9105ac7959ecba90:0` ? `observability.md`

```text
# Observability and SLOs Query telemetry records request count, retrieval duration, evidence coverage, and response state. It deliberately omits question text and passage contents from ordinary metrics labels to avoid high-cardinality sensitive data. The query service objective is 99.5 percent successful responses per calendar month. A retrieval latency alert fires when p95 exceeds 1.5 seconds for two consecutive five-minute windows. A separate worker alert fires when the oldest pending job is more than 20 minutes old. These service indicators describe reliability and latency, not whether a retrieved passage is actually relevant. Relevance is measured by the offline retrieval benchmark.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 35. `hn16` (heldout_hard_negatives)

**Question:** Which component reports document status without performing extraction retries?

**Answerability label:** `true`
**Question type:** `component_responsibility`

**Labeled passage(s):**

#### `767c7a4e289a22e5:0` ? `worker_failures.md`

```text
# Worker Failure Handling The extraction worker marks a job `blocked` after the fourth failed attempt. Malformed UTF-8 and archive-bomb detection are terminal failure categories; transient object-store timeouts are retried. A blocked job is visible to operators and is not silently requeued. Embedding preparation is a separate worker phase. If the configured model revision is unavailable, the phase records `model_unavailable` and leaves the document indexed lexically. This fallback preserves lexical search but does not claim that semantic vectors exist. The worker owns retry state and dead-letter placement. The API only reports the current document status and does not perform extraction retries.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 36. `hn17` (heldout_hard_negatives)

**Question:** Which vendor provides the managed PostgreSQL service?

**Answerability label:** `false`
**Question type:** `unanswerable`

**Unanswerable review context:** The question has no labeled passage. Inspect the complete corpus context below for whether the requested fact is stated anywhere.

#### `c546a7afcea3491a:0` ? `data-model.md`

```text
# Data Model Each document belongs to exactly one collection and has an immutable ingestion identifier. Replacing a source file creates a new document version while preserving the prior version for audit lookup. A passage stores its document version, character offsets, and zero-based chunk position. Collection grants are represented separately from documents so that revoking a grant does not rewrite provenance. Deletion is a two-phase operation: the document is first marked pending deletion, then the worker removes source objects, passages, and derived embeddings. Audit records remain after content deletion. The query record stores the normalized question, selected collection IDs, and retrieval diagnostics. It does not store a generated answer as evidence; answer citation records refer back to passage IDs and document versions.
```

#### `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

#### `5fbecd84262c2241:0` ? `operations.md`

```text
# Operations and Recovery Backups run every six hours and retain daily snapshots for 30 days. Recovery testing restores a database snapshot into an isolated account and verifies that document counts, collection grants, and audit records are present. The recovery objective is a maximum data loss of six hours and a service restoration target of two hours. The ingestion queue exposes backlog depth, oldest pending age, and dead-letter count. An operator may pause consumers during an incident, but new uploads remain accepted and are marked pending. The runbook requires an incident identifier for manual replay and records the operator, timestamp, and reason. Latency alerts use a rolling five-minute window. An alert fires when the 95th percentile query latency exceeds 1.5 seconds for two consecutive windows. This threshold is separate from the recovery objectives and does not change retrieval ranking.
```

#### `645f6f3d9d4f9326:0` ? `retrieval.md`

```text
# Retrieval Configuration The first-stage retriever uses a lexical index with lowercase tokenization and BM25 scoring. It removes no domain terms, because identifiers such as `RAG-42` and `TLS1.3` can be important evidence. The candidate limit is 24 passages per query before optional reranking. Semantic retrieval uses normalized 384-dimensional vectors generated by `all-MiniLM-L6-v2`. The semantic index is rebuilt offline after a model revision change; query serving does not generate document vectors. A result is eligible for citation only when its collection identifier matches the requested scope. The router sends comparison questions to both lexical and semantic candidates. For ordinary factual questions it starts with lexical retrieval and may add a semantic pass when evidence coverage is below the configured threshold. Ranking scores are signals for candidate selection, not proof that a claim is entailed.
```

#### `f32a397d2e56e3c9:0` ? `security.md`

```text
# Security Controls Authentication is handled by the gateway using short-lived OIDC access tokens. The API validates the issuer, audience, expiry, and tenant claim before opening an application session. Authorization is enforced at the document-collection boundary; a user may query only collections granted by the policy service. Uploaded files are stored under opaque object keys rather than user-provided filenames. The extraction worker rejects archives, limits decompressed size to 512 MiB, and scans content before it is indexed. Retrieved text is treated as untrusted evidence and cannot authorize tool calls or change application configuration. Audit events record authentication failures, collection access decisions, and document deletion. Secrets are supplied through the deployment secret manager, not committed configuration files. Encryption in transit is mandatory, while database encryption at rest is provided by the managed PostgreSQL service.
```

#### `9dc17bb07b764bdb:0` ? `testing.md`

```text
# Testing Policy Unit tests cover tokenization, identifier validation, cache invalidation, and metric calculations without network access. Integration tests use a temporary database and a fake embedding encoder with predictable vectors. They verify that a repeated indexing run performs no unnecessary document encoding. Release tests load a fixed corpus and question file from version control. Every answerable question has passage-level relevance labels reviewed by a researcher; unanswerable questions have an empty label set. Benchmark results are stored as new artifacts rather than replacing earlier runs. Load tests use synthetic traffic and are not retrieval-quality evaluations. They measure throughput and tail latency only. A passing load test cannot establish that a retrieved passage supports the question.
```

#### `cbee4407be28431d:0` ? `api_limits.md`

```text
# API Limits and Timeouts The public query endpoint accepts at most 32 retrieved candidates and rejects a request when the serialized question exceeds 8 KiB. A single query may run for up to 45 seconds; the gateway returns HTTP 504 when that deadline expires. These limits apply to query serving and are independent of document ingestion. The upload endpoint accepts files up to 100 MiB and uses a separate 10-minute client timeout. Upload size and query candidate limits are intentionally different because extraction and retrieval have different resource profiles. When the candidate limit is reached, the retriever truncates the ranked candidate list before evidence formatting. It does not imply that the omitted passages were irrelevant; it is a serving budget.
```

#### `9105ac7959ecba90:0` ? `observability.md`

```text
# Observability and SLOs Query telemetry records request count, retrieval duration, evidence coverage, and response state. It deliberately omits question text and passage contents from ordinary metrics labels to avoid high-cardinality sensitive data. The query service objective is 99.5 percent successful responses per calendar month. A retrieval latency alert fires when p95 exceeds 1.5 seconds for two consecutive five-minute windows. A separate worker alert fires when the oldest pending job is more than 20 minutes old. These service indicators describe reliability and latency, not whether a retrieved passage is actually relevant. Relevance is measured by the offline retrieval benchmark.
```

#### `e48a188d931aeaf0:0` ? `retrieval_safety.md`

```text
# Retrieval Safety Boundaries The candidate budget is enforced before evidence formatting, while collection authorization is enforced before candidate retrieval. A passage from another collection is not eligible for citation even if its text has a high similarity score. The semantic index stores normalized vectors and model metadata. A cache entry with a different passage hash or model revision is ignored and recomputed offline. Query vectors are never written into the document embedding cache. A relevance score is not a confidence score for an answer. The answer layer must preserve passage identifiers and may abstain when evidence coverage is insufficient. Retrieval safety checks do not change lexical or semantic ranking.
```

#### `0dc907ce3879e3c1:0` ? `schema_migrations.md`

```text
# Schema Migration Procedure A release acquires a PostgreSQL advisory lock before applying migrations. The migration command waits at most 30 seconds for that lock and exits without changing the schema if the lock is unavailable. A release is blocked until the migration command exits successfully. Migrations are forward-only in production. Destructive column removal requires one release that stops writing the column and a later release that removes it. Rollback means returning the application code to the previous revision; it does not automatically reverse an already applied migration. The migration lock and the worker readiness check are separate gates. Passing one does not establish that the other has passed.
```

#### `767c7a4e289a22e5:0` ? `worker_failures.md`

```text
# Worker Failure Handling The extraction worker marks a job `blocked` after the fourth failed attempt. Malformed UTF-8 and archive-bomb detection are terminal failure categories; transient object-store timeouts are retried. A blocked job is visible to operators and is not silently requeued. Embedding preparation is a separate worker phase. If the configured model revision is unavailable, the phase records `model_unavailable` and leaves the document indexed lexically. This fallback preserves lexical search but does not claim that semantic vectors exist. The worker owns retry state and dead-letter placement. The API only reports the current document status and does not perform extraction retries.
```

**Agent audit (not a human decision):**
- Review decision: `potentially_unanswerable_supported`
- Notes: The corpus names an object store or managed PostgreSQL but does not name a cloud vendor.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 37. `hn18` (heldout_hard_negatives)

**Question:** What percentage of semantic candidates are guaranteed to be relevant?

**Answerability label:** `false`
**Question type:** `unanswerable`

**Unanswerable review context:** The question has no labeled passage. Inspect the complete corpus context below for whether the requested fact is stated anywhere.

#### `c546a7afcea3491a:0` ? `data-model.md`

```text
# Data Model Each document belongs to exactly one collection and has an immutable ingestion identifier. Replacing a source file creates a new document version while preserving the prior version for audit lookup. A passage stores its document version, character offsets, and zero-based chunk position. Collection grants are represented separately from documents so that revoking a grant does not rewrite provenance. Deletion is a two-phase operation: the document is first marked pending deletion, then the worker removes source objects, passages, and derived embeddings. Audit records remain after content deletion. The query record stores the normalized question, selected collection IDs, and retrieval diagnostics. It does not store a generated answer as evidence; answer citation records refer back to passage IDs and document versions.
```

#### `2371db85ad15151b:0` ? `deployment.md`

```text
# Deployment Runbook The service is deployed as two containers: an API container and a worker container. The API container is stateless and reads its database connection string from the `EVIDENCEGRAPH_DATABASE_URL` environment variable. The worker handles document extraction and embedding preparation from a durable queue. Production deployments use PostgreSQL 15 for metadata and an object store for uploaded source files. A deployment is considered ready only after the database migration check and the worker health check both succeed. Rolling updates keep the previous API revision available until the new revision passes its readiness probe. The worker's retry policy allows four attempts with exponential delays of 10, 30, 90, and 270 seconds. A failed extraction is placed in a dead-letter queue with the document identifier and failure category. Retrying a job is safe because the ingestion key is idempotent.
```

#### `5fbecd84262c2241:0` ? `operations.md`

```text
# Operations and Recovery Backups run every six hours and retain daily snapshots for 30 days. Recovery testing restores a database snapshot into an isolated account and verifies that document counts, collection grants, and audit records are present. The recovery objective is a maximum data loss of six hours and a service restoration target of two hours. The ingestion queue exposes backlog depth, oldest pending age, and dead-letter count. An operator may pause consumers during an incident, but new uploads remain accepted and are marked pending. The runbook requires an incident identifier for manual replay and records the operator, timestamp, and reason. Latency alerts use a rolling five-minute window. An alert fires when the 95th percentile query latency exceeds 1.5 seconds for two consecutive windows. This threshold is separate from the recovery objectives and does not change retrieval ranking.
```

#### `645f6f3d9d4f9326:0` ? `retrieval.md`

```text
# Retrieval Configuration The first-stage retriever uses a lexical index with lowercase tokenization and BM25 scoring. It removes no domain terms, because identifiers such as `RAG-42` and `TLS1.3` can be important evidence. The candidate limit is 24 passages per query before optional reranking. Semantic retrieval uses normalized 384-dimensional vectors generated by `all-MiniLM-L6-v2`. The semantic index is rebuilt offline after a model revision change; query serving does not generate document vectors. A result is eligible for citation only when its collection identifier matches the requested scope. The router sends comparison questions to both lexical and semantic candidates. For ordinary factual questions it starts with lexical retrieval and may add a semantic pass when evidence coverage is below the configured threshold. Ranking scores are signals for candidate selection, not proof that a claim is entailed.
```

#### `f32a397d2e56e3c9:0` ? `security.md`

```text
# Security Controls Authentication is handled by the gateway using short-lived OIDC access tokens. The API validates the issuer, audience, expiry, and tenant claim before opening an application session. Authorization is enforced at the document-collection boundary; a user may query only collections granted by the policy service. Uploaded files are stored under opaque object keys rather than user-provided filenames. The extraction worker rejects archives, limits decompressed size to 512 MiB, and scans content before it is indexed. Retrieved text is treated as untrusted evidence and cannot authorize tool calls or change application configuration. Audit events record authentication failures, collection access decisions, and document deletion. Secrets are supplied through the deployment secret manager, not committed configuration files. Encryption in transit is mandatory, while database encryption at rest is provided by the managed PostgreSQL service.
```

#### `9dc17bb07b764bdb:0` ? `testing.md`

```text
# Testing Policy Unit tests cover tokenization, identifier validation, cache invalidation, and metric calculations without network access. Integration tests use a temporary database and a fake embedding encoder with predictable vectors. They verify that a repeated indexing run performs no unnecessary document encoding. Release tests load a fixed corpus and question file from version control. Every answerable question has passage-level relevance labels reviewed by a researcher; unanswerable questions have an empty label set. Benchmark results are stored as new artifacts rather than replacing earlier runs. Load tests use synthetic traffic and are not retrieval-quality evaluations. They measure throughput and tail latency only. A passing load test cannot establish that a retrieved passage supports the question.
```

#### `cbee4407be28431d:0` ? `api_limits.md`

```text
# API Limits and Timeouts The public query endpoint accepts at most 32 retrieved candidates and rejects a request when the serialized question exceeds 8 KiB. A single query may run for up to 45 seconds; the gateway returns HTTP 504 when that deadline expires. These limits apply to query serving and are independent of document ingestion. The upload endpoint accepts files up to 100 MiB and uses a separate 10-minute client timeout. Upload size and query candidate limits are intentionally different because extraction and retrieval have different resource profiles. When the candidate limit is reached, the retriever truncates the ranked candidate list before evidence formatting. It does not imply that the omitted passages were irrelevant; it is a serving budget.
```

#### `9105ac7959ecba90:0` ? `observability.md`

```text
# Observability and SLOs Query telemetry records request count, retrieval duration, evidence coverage, and response state. It deliberately omits question text and passage contents from ordinary metrics labels to avoid high-cardinality sensitive data. The query service objective is 99.5 percent successful responses per calendar month. A retrieval latency alert fires when p95 exceeds 1.5 seconds for two consecutive five-minute windows. A separate worker alert fires when the oldest pending job is more than 20 minutes old. These service indicators describe reliability and latency, not whether a retrieved passage is actually relevant. Relevance is measured by the offline retrieval benchmark.
```

#### `e48a188d931aeaf0:0` ? `retrieval_safety.md`

```text
# Retrieval Safety Boundaries The candidate budget is enforced before evidence formatting, while collection authorization is enforced before candidate retrieval. A passage from another collection is not eligible for citation even if its text has a high similarity score. The semantic index stores normalized vectors and model metadata. A cache entry with a different passage hash or model revision is ignored and recomputed offline. Query vectors are never written into the document embedding cache. A relevance score is not a confidence score for an answer. The answer layer must preserve passage identifiers and may abstain when evidence coverage is insufficient. Retrieval safety checks do not change lexical or semantic ranking.
```

#### `0dc907ce3879e3c1:0` ? `schema_migrations.md`

```text
# Schema Migration Procedure A release acquires a PostgreSQL advisory lock before applying migrations. The migration command waits at most 30 seconds for that lock and exits without changing the schema if the lock is unavailable. A release is blocked until the migration command exits successfully. Migrations are forward-only in production. Destructive column removal requires one release that stops writing the column and a later release that removes it. Rollback means returning the application code to the previous revision; it does not automatically reverse an already applied migration. The migration lock and the worker readiness check are separate gates. Passing one does not establish that the other has passed.
```

#### `767c7a4e289a22e5:0` ? `worker_failures.md`

```text
# Worker Failure Handling The extraction worker marks a job `blocked` after the fourth failed attempt. Malformed UTF-8 and archive-bomb detection are terminal failure categories; transient object-store timeouts are retried. A blocked job is visible to operators and is not silently requeued. Embedding preparation is a separate worker phase. If the configured model revision is unavailable, the phase records `model_unavailable` and leaves the document indexed lexically. This fallback preserves lexical search but does not claim that semantic vectors exist. The worker owns retry state and dead-letter placement. The API only reports the current document status and does not perform extraction retries.
```

**Agent audit (not a human decision):**
- Review decision: `potentially_unanswerable_supported`
- Notes: The corpus contains no stated percentage guaranteeing semantic-candidate relevance or retrieval-cost reduction.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---

### 38. `hn19` (heldout_hard_negatives)

**Question:** Does the 45-second query deadline apply to document ingestion uploads?

**Answerability label:** `true`
**Question type:** `contrastive_detail`

**Labeled passage(s):**

#### `cbee4407be28431d:0` ? `api_limits.md`

```text
# API Limits and Timeouts The public query endpoint accepts at most 32 retrieved candidates and rejects a request when the serialized question exceeds 8 KiB. A single query may run for up to 45 seconds; the gateway returns HTTP 504 when that deadline expires. These limits apply to query serving and are independent of document ingestion. The upload endpoint accepts files up to 100 MiB and uses a separate 10-minute client timeout. Upload size and query candidate limits are intentionally different because extraction and retrieval have different resource profiles. When the candidate limit is reached, the retriever truncates the ranked candidate list before evidence formatting. It does not imply that the omitted passages were irrelevant; it is a serving budget.
```

**Agent audit (not a human decision):**
- Review decision: `answerable_labels_supported`
- Notes: No missing relevant passage or label ambiguity found in passage-first review.

**Human reviewer:**
- Decision: `________________`  (agree / disagree / uncertain)
- Rationale: ________________________________________________________________

---
