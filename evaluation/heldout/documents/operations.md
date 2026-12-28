# Operations and Recovery

Backups run every six hours and retain daily snapshots for 30 days. Recovery
testing restores a database snapshot into an isolated account and verifies that
document counts, collection grants, and audit records are present. The recovery
objective is a maximum data loss of six hours and a service restoration target
of two hours.

The ingestion queue exposes backlog depth, oldest pending age, and dead-letter
count. An operator may pause consumers during an incident, but new uploads
remain accepted and are marked pending. The runbook requires an incident
identifier for manual replay and records the operator, timestamp, and reason.

Latency alerts use a rolling five-minute window. An alert fires when the 95th
percentile query latency exceeds 1.5 seconds for two consecutive windows. This
threshold is separate from the recovery objectives and does not change retrieval
ranking.
